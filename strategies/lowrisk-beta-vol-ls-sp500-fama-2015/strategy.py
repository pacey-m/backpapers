"""Low beta and low volatility long-short (S&P 500).

Paper: Fama, E. F. and French, K. R. (2015), "Dissecting Anomalies with a
Five-Factor Model", Review of Financial Studies. doi:10.1093/rfs/hhv043

Rules (meta.json "rules"):
1. At each month-end decision date, take the current S&P 500 members that have
   at least 252 sessions of adjusted closes.
2. For each stock compute daily simple returns over the last 252 sessions.
   Compute its volatility (standard deviation of daily returns) and its beta
   against SPY's daily returns over the same window (covariance divided by SPY
   variance).
3. Rank stocks cross-sectionally by beta and by volatility, using percentile
   ranks from 0 to 1. The risk score is the average of the two percentile ranks.
4. Long the 20% of stocks with the lowest risk score, equal weighted, with total
   long weight +0.5.
5. Short the 20% of stocks with the highest risk score, equal weighted, with
   total short weight -0.5.
6. SPY has weight 0 always. Gross exposure is 1.0, and the remaining capital is
   cash.
7. Hold until the next month-end, then re-form the portfolio.

Implementation notes
* The window is the last 253 closes (252 daily returns). Stocks with any missing
  close in that window, or a non-finite return, are dropped. If the window has
  fewer than 253 rows or SPY is incomplete, no positions are held.
* Percentile rank = (rank - 1) / (n - 1), average rank for ties, so it runs
  from 0 to 1.
* Each leg holds floor(20% of eligible stocks). Ties in the risk score are
  broken alphabetically by ticker (stable sort on a ticker-sorted series).
* Volatility and beta both use sample (ddof=1) moments; the ddof cancels in beta.
* The engine's forced first decision is not a month-end; the portfolio is formed
  the same way there.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
WINDOW = 252
QUANTILE = 0.20
LONG_TOTAL = 0.5
SHORT_TOTAL = -0.5


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {MARKET: 0.0}
        if MARKET not in prices.columns or len(prices) < WINDOW + 1:
            return out
        win = prices.iloc[-(WINDOW + 1):]
        spy = win[MARKET]
        if spy.isna().any():
            return out

        stocks = win.drop(columns=[MARKET])
        stocks = stocks.loc[:, stocks.notna().all()]
        rets = stocks.pct_change().iloc[1:]
        rets = rets.loc[:, np.isfinite(rets.to_numpy()).all(axis=0)]
        mkt = spy.pct_change().iloc[1:]

        n_obs = len(mkt)
        mkt_c = mkt - mkt.mean()
        mkt_var = float((mkt_c ** 2).sum()) / (n_obs - 1)
        if not np.isfinite(mkt_var) or mkt_var <= 0.0 or rets.shape[1] < 2:
            return out

        rets_c = rets - rets.mean()
        beta = rets_c.mul(mkt_c, axis=0).sum() / (n_obs - 1) / mkt_var
        vol = rets.std(ddof=1)

        valid = np.isfinite(beta) & np.isfinite(vol)
        beta, vol = beta[valid], vol[valid]
        n = len(beta)
        k = int(n * QUANTILE)
        if n < 2 or k < 1:
            return out

        beta_pct = (beta.rank(method="average") - 1.0) / (n - 1)
        vol_pct = (vol.rank(method="average") - 1.0) / (n - 1)
        score = ((beta_pct + vol_pct) / 2.0).sort_index()
        ordered = score.sort_values(kind="mergesort")

        for t in ordered.index[:k]:
            out[str(t)] = LONG_TOTAL / k
        for t in ordered.index[-k:]:
            out[str(t)] = SHORT_TOTAL / k
        return out
