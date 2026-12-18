"""Commodity futures idiosyncratic volatility long-short.

Paper: Fuertes, A.-M., Miffre, J. and Fernandez-Perez, A. (2015), "Commodity
Strategies Based on Momentum, Term Structure, and Idiosyncratic Volatility",
Journal of Futures Markets 35(3), 274-297. doi:10.1002/fut.21656

Rules (meta.json "rules"):
1. Universe: the 23 listed commodity futures. At each month-end decision, use
   daily returns of each future over the past 252 sessions (about 12 months).
   Use only futures with a full window of data.
2. Market factor: the daily equal-weighted average return of all available
   futures in the universe (a proxy for the S&P-GSCI).
3. For each future, regress its daily return on a constant and the market
   factor by OLS over the window. IVol is the standard deviation of the
   residuals.
4. Rank futures by IVol. Long the lowest quintile (round N/5, at least 2
   names), short the highest quintile (same count), equal weights.
5. Weights: +0.5 split equally across longs and -0.5 split equally across
   shorts, so gross exposure is 1.0. All other weights are 0.
6. Hold for the month and recompute at the next month-end. Expect to be
   invested all the time, long and short.

Implementation notes
* Returns are simple daily returns of the back-adjusted settlement prices; the
  window is the last 252 returns (253 rows). A future with any missing or
  non-finite return in the window is dropped ("full window of data").
* The market factor is the cross-sectional mean of the usable futures' returns
  on each day, so it is built from the same futures that are ranked.
* IVol is the residual standard deviation (ddof=1); the ddof choice does not
  change the ranking, since every future uses the same 252 observations.
* Ties in IVol are broken by ticker name, so the result is deterministic.
* Following the extraction notes, if fewer than 10 futures are usable the
  strategy returns None (no change) rather than trading a tiny cross-section.
* The engine's forced first decision is not a month-end; the rule is applied
  to the latest 252 sessions there as well.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252
MIN_FUTURES = 10
MIN_PER_SIDE = 2
LONG_TOTAL = 0.5
SHORT_TOTAL = -0.5


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < WINDOW + 1:
            return None
        window = prices.iloc[-(WINDOW + 1):]
        rets = window.pct_change().iloc[1:].replace([np.inf, -np.inf], np.nan)
        usable = sorted(c for c in rets.columns if c in self.universe and bool(rets[c].notna().all()))
        n_all = len(usable)
        if n_all < MIN_FUTURES:
            return None

        y = rets[usable].to_numpy(dtype=float)               # T x N
        market = y.mean(axis=1)                               # equal-weighted factor
        x = np.column_stack([np.ones(len(market)), market])   # T x 2
        coef, _, _, _ = np.linalg.lstsq(x, y, rcond=None)
        resid = y - x @ coef
        ivol = resid.std(axis=0, ddof=1)

        ranked = sorted(zip(ivol.tolist(), usable))           # ties broken by ticker
        if not all(np.isfinite(v) for v, _ in ranked):
            return None
        n = max(MIN_PER_SIDE, int(round(n_all / 5)))
        longs = [t for _, t in ranked[:n]]
        shorts = [t for _, t in ranked[-n:]]

        out: dict[str, float] = {t: 0.0 for t in self.universe}
        for t in longs:
            out[t] = LONG_TOTAL / n
        for t in shorts:
            out[t] = SHORT_TOTAL / n
        return out
