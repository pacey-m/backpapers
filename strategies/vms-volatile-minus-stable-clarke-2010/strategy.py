"""Volatile-Minus-Stable (VMS) idiosyncratic volatility factor.

Paper: Clarke, R., de Silva, H. and Thorley, S. R. (2010), "Know Your VMS
Exposure", The Journal of Portfolio Management 36(2), 52-59.
doi:10.3905/jpm.2010.36.2.052

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each month-end decision date, plus SPY as the
   market proxy.
2. At each month-end, take the last 252 sessions of daily returns for each stock
   and for SPY. Require at least 200 valid observations for the stock.
3. For each stock, regress its daily returns on SPY's daily returns (with an
   intercept). The stock's idiosyncratic volatility is the standard deviation
   of the residuals.
4. Rank the stocks by idiosyncratic volatility. The top 30% (most volatile) is
   the V group and the bottom 30% (most stable) is the S group.
5. Weights: V stocks equal-weighted, summing to +0.5. S stocks equal-weighted,
   summing to -0.5. Gross exposure is 1.0, and all other stocks get zero weight.
6. Rebalance monthly. Trades execute at the next session's close. SPY is not
   traded and its weight is always 0.

Implementation notes
* lookback = 253 rows gives 252 daily returns. A stock's valid observations are
  the sessions where both its return and SPY's return are finite; stocks with
  fewer than 200 are skipped (so recent listings with partial history can
  qualify only if they have at least 200 valid returns).
* OLS with intercept on the valid observations; the residual standard deviation
  uses ddof=1 (residuals have mean zero). Stocks with no SPY variation in their
  sample or a non-finite result are skipped.
* Group size is floor(30% of qualifying stocks) for each side. Ties in
  volatility are broken by ticker so the result is deterministic.
* If fewer than 20 stocks qualify, the strategy returns None and keeps the
  previous positions (extraction-step note).
* The engine's forced first decision is not a month-end; the portfolio is
  built normally there from the latest 252 returns.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
WINDOW = 252
MIN_OBS = 200
GROUP_FRACTION = 0.30
SIDE_GROSS = 0.5
MIN_STOCKS = 20


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if MARKET not in prices.columns:
            return None
        stocks = prices.drop(columns=[MARKET])
        rets = stocks.pct_change(fill_method=None).iloc[-WINDOW:]
        mkt = prices[MARKET].pct_change(fill_method=None).iloc[-WINDOW:]

        y = rets.to_numpy(dtype=float)
        x = mkt.to_numpy(dtype=float)[:, None]
        valid = np.isfinite(y) & np.isfinite(x)
        n = valid.sum(axis=0).astype(float)

        with np.errstate(divide="ignore", invalid="ignore"):
            mean_x = np.where(valid, x, 0.0).sum(axis=0) / n
            mean_y = np.where(valid, y, 0.0).sum(axis=0) / n
            dx = np.where(valid, x - mean_x, 0.0)
            dy = np.where(valid, y - mean_y, 0.0)
            sxx = (dx * dx).sum(axis=0)
            sxy = (dx * dy).sum(axis=0)
            syy = (dy * dy).sum(axis=0)
            ssr = np.maximum(syy - sxy * sxy / sxx, 0.0)
            vol = np.sqrt(ssr / (n - 1.0))

        ok = (n >= MIN_OBS) & (sxx > 0.0) & np.isfinite(vol)
        if int(ok.sum()) < MIN_STOCKS:
            return None

        table = pd.DataFrame(
            {"ticker": stocks.columns[ok].astype(str), "vol": vol[ok]}
        ).sort_values(["vol", "ticker"], kind="mergesort")
        k = int(len(table) * GROUP_FRACTION)
        if k < 1:
            return None

        stable = table["ticker"].iloc[:k].tolist()
        volatile = table["ticker"].iloc[-k:].tolist()
        w = SIDE_GROSS / k
        out: dict[str, float] = {t: float(w) for t in volatile}
        for t in stable:
            out[t] = float(-w)
        return out
