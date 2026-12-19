"""Commodity futures HP-filter residual reversal.

Paper: Yu, J. and Ryu, D. (2020), "Effects of commodity exchange-traded note
introductions: Adjustment for seasonality", Borsa Istanbul Review.
doi:10.1016/j.bir.2020.04.001

Rules (meta.json "rules"):
1. At each month-end, for each of the 12 futures, build the log price index by
   cumulating daily log returns of the back-adjusted front contract over the
   last ~660 sessions (about 30 months).
2. Sample the index at month-ends to get about 30 monthly observations.
3. Apply a two-sided Hodrick-Prescott filter with lambda=14400 (the monthly
   convention) to this monthly log index.
4. The 'irrational' residual is the last observation minus its fitted trend,
   divided by the standard deviation of the residual series for that future.
5. Rank the 12 futures by this standardized residual.
6. Go long the 4 futures with the lowest residuals at weight +1/4 each.
7. Go short the 4 futures with the highest residuals at weight -1/4 each.
8. Gross exposure is 2 and net exposure is 0. Hold until the next month-end,
   then recompute.
9. Skip any future with fewer than 24 monthly observations. If fewer than 6
   futures are valid, hold no position.

Implementation notes
* The log index is log(price) - log(first valid price in the window), which
  equals the cumulated daily log returns of the back-adjusted series.
* Month-end observations are the last value of each calendar month in the
  window (the first month may be partial; its last value still counts). The
  decision date's value is the last observation. The engine's forced initial
  decision is not a month-end; there the latest close stands in for it.
* HP filter: solve (I + lambda * D'D) tau = y with D the second-difference
  matrix, using numpy.
* The residual standard deviation uses ddof=1 (pandas/sample convention). A
  future whose residual std is zero or not finite is treated as invalid.
* Ties in the ranking are broken by ticker name.
* Ambiguity: with 6 or 7 valid futures the 4 lowest and 4 highest would overlap.
  The simplest non-overlapping reading is used: k = min(4, valid // 2) futures
  on each side, each still at +/-1/4 (so gross is below 2 in that case).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HP_LAMBDA = 14400.0
N_SIDE = 4
SIDE_WEIGHT = 0.25
MIN_MONTHS = 24
MIN_VALID = 6


def _hp_trend(y: np.ndarray, lam: float) -> np.ndarray:
    n = len(y)
    d = np.zeros((n - 2, n))
    for i in range(n - 2):
        d[i, i] = 1.0
        d[i, i + 1] = -2.0
        d[i, i + 2] = 1.0
    a = np.eye(n) + lam * (d.T @ d)
    return np.linalg.solve(a, y)


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "NG=F", "HO=F", "RB=F", "GC=F", "SI=F",
        "HG=F", "ZC=F", "ZS=F", "ZW=F", "LE=F", "HE=F",
    ]
    rebalance = "M"
    lookback = 660

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        scores: dict[str, float] = {}
        for t in self.universe:
            if t not in prices.columns:
                continue
            s = prices[t].dropna()
            s = s[s > 0]
            if len(s) < 2:
                continue
            log_index = np.log(s) - float(np.log(s.iloc[0]))
            monthly = log_index.groupby(log_index.index.to_period("M")).last().dropna()
            if len(monthly) < MIN_MONTHS:
                continue
            y = monthly.to_numpy(dtype=float)
            resid = y - _hp_trend(y, HP_LAMBDA)
            sd = float(np.std(resid, ddof=1))
            if not np.isfinite(sd) or sd <= 0.0:
                continue
            z = float(resid[-1]) / sd
            if np.isfinite(z):
                scores[t] = z

        if len(scores) < MIN_VALID:
            return {}

        ranked = sorted(scores.items(), key=lambda kv: (kv[1], kv[0]))
        k = min(N_SIDE, len(ranked) // 2)
        out: dict[str, float] = {}
        for t, _ in ranked[:k]:
            out[t] = SIDE_WEIGHT
        for t, _ in ranked[-k:]:
            out[t] = -SIDE_WEIGHT
        return out
