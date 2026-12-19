"""Low-beta plus momentum composite long-short on S&P 500 stocks.

Paper: Clarke, R., de Silva, H. and Thorley, S. R. (2016), "Fundamentals of
Efficient Factor Investing" (corrected May 2017), Financial Analysts Journal
72(6). doi:10.2469/faj.v72.n6.3

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time). SPY is used
   only as the market series for beta and always has weight 0.
2. Decide on the last session of each month, using the adjusted daily closes
   available.
3. Beta: for each stock with at least 240 sessions of history, take the last 252
   sessions (or fewer if the stock has fewer, but at least 240) of daily
   returns. Beta = covariance(stock return, SPY return) / variance(SPY return).
4. Momentum: the return from the close 252 sessions ago to the close 21 sessions
   ago (12-1 month), skipping the latest month.
5. Drop stocks lacking either value. Compute cross-sectional z-scores of
   momentum and of negative beta. Composite score = 0.5*z(momentum) +
   0.5*z(-beta).
6. Go long the top 20% of stocks by composite score at equal weights summing to
   +0.5, and short the bottom 20% at equal weights summing to -0.5. Gross
   exposure is 1, net exposure 0, and no cash is used beyond that.
7. Hold until the next month-end rebalance, then recompute everything and
   replace the whole book with the new targets.

Implementation notes
* Returns are simple daily returns of adjusted closes over the last 253 rows
  (252 returns), aligned by date with SPY. A stock's beta uses only the dates
  where both its return and SPY's are valid, and requires at least 240 such
  observations. Covariance and variance both use the sample (n-1) estimator,
  computed on the same dates, so the choice cancels out.
* "Close 252 sessions ago" is prices.iloc[-253] and "close 21 sessions ago" is
  prices.iloc[-22]; momentum needs both to be valid and positive. In practice
  this means a stock needs 253 rows of prices to be scored.
* z-scores use the cross-sectional mean and sample standard deviation of the
  stocks that have both values; a zero standard deviation gives a z-score of 0.
* Quintile size k = floor(20% of scored stocks). Ties in the composite score are
  broken by ticker (alphabetical) so the result is deterministic. If k is 0,
  the book is flat.
* The extraction notes suggested holding nothing when fewer than 50 stocks pass
  the filters; the rules do not say this, so it is not implemented (with ~500
  members it essentially never applies).
* Every decision returns the full target: stocks not named get weight 0, so the
  whole book is replaced. SPY is returned with weight 0.0.
* The engine's forced first decision is not a month-end; it is treated the same
  way (latest close as of that date).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
BETA_WINDOW = 252       # daily returns used for beta
MIN_BETA_OBS = 240      # minimum valid returns for a beta
MOM_START = 252         # momentum from the close 252 sessions ago ...
MOM_END = 21            # ... to the close 21 sessions ago
QUANTILE = 0.20
SIDE_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 300

    @staticmethod
    def _betas(prices: pd.DataFrame) -> pd.Series:
        window = prices.iloc[-(BETA_WINDOW + 1):]
        rets = window.pct_change(fill_method=None).iloc[1:]
        stocks = rets.drop(columns=[MARKET])
        r = stocks.to_numpy(dtype=float)
        m = rets[MARKET].to_numpy(dtype=float)[:, None]
        mask = np.isfinite(r) & np.isfinite(m)
        n = mask.sum(axis=0).astype(float)
        with np.errstate(divide="ignore", invalid="ignore"):
            r_bar = np.where(mask, r, 0.0).sum(axis=0) / n
            m_bar = np.where(mask, m, 0.0).sum(axis=0) / n
            cov = np.where(mask, (r - r_bar) * (m - m_bar), 0.0).sum(axis=0) / (n - 1.0)
            var = np.where(mask, (m - m_bar) ** 2, 0.0).sum(axis=0) / (n - 1.0)
            beta = cov / var
        ok = (n >= MIN_BETA_OBS) & np.isfinite(beta) & (var > 0.0)
        return pd.Series(np.where(ok, beta, np.nan), index=stocks.columns)

    @staticmethod
    def _momentum(prices: pd.DataFrame) -> pd.Series:
        stocks = prices.drop(columns=[MARKET])
        if len(stocks) < MOM_START + 1:
            return pd.Series(np.nan, index=stocks.columns)
        p_start = stocks.iloc[-(MOM_START + 1)]
        p_end = stocks.iloc[-(MOM_END + 1)]
        valid = (p_start > 0.0) & (p_end > 0.0)
        return (p_end / p_start - 1.0).where(valid)

    @staticmethod
    def _zscore(x: pd.Series) -> pd.Series:
        sd = float(x.std(ddof=1))
        if not math.isfinite(sd) or sd <= 0.0:
            return pd.Series(0.0, index=x.index)
        return (x - x.mean()) / sd

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {MARKET: 0.0}
        if MARKET not in prices.columns or len(prices) < MIN_BETA_OBS + 1:
            return out

        data = pd.DataFrame({"beta": self._betas(prices), "mom": self._momentum(prices)})
        data = data.replace([np.inf, -np.inf], np.nan).dropna()
        if data.empty:
            return out

        score = 0.5 * self._zscore(data["mom"]) + 0.5 * self._zscore(-data["beta"])
        k = int(math.floor(QUANTILE * len(score)))
        if k <= 0:
            return out

        ranked = (
            pd.DataFrame({"score": score, "ticker": score.index.astype(str)})
            .sort_values(["score", "ticker"], ascending=[False, True], kind="mergesort")
        )
        longs = list(ranked["ticker"].iloc[:k])
        shorts = list(ranked["ticker"].iloc[-k:])

        w = SIDE_GROSS / k
        for t in longs:
            out[t] = float(w)
        for t in shorts:
            out[t] = float(-w)
        return out
