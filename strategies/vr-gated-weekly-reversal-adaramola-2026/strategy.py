"""Variance-ratio-gated weekly reversal (long-short S&P 500).

Paper: Adaramola, A. O., Obisesan, O. G. and Owolabi, C. O. (2026), "Does the
Stock Market Price Follow the Random Walk Hypothesis? Evidence from Selected
Nigerian Firms", British Journal of Contemporary Research.
doi:10.67693/bjcr-f963xv6r

Rules (meta.json "rules"):
1. Decision date: the last session of each week. Universe: the S&P 500 members
   on that date that have at least 260 sessions of adjusted closes.
2. For each stock, compute daily log returns over the last 250 sessions.
   Compute the 5-day variance ratio VR = var(overlapping 5-day log returns) /
   (5 * var(daily log returns)) over the same window.
3. A stock is eligible if VR < 1. Stocks with VR >= 1 get weight 0.
4. Among eligible stocks, rank by the 5-session return (close_t / close_{t-5} - 1).
5. Long the 20% of eligible stocks with the lowest 5-day return, equal-weighted,
   total long weight +0.5.
6. Short the 20% of eligible stocks with the highest 5-day return,
   equal-weighted, total short weight -0.5.
7. Net exposure is 0 and gross exposure is 1.0. Weights are reset every week,
   and trades execute at the next session's close.
8. If fewer than 50 stocks are eligible, hold no positions that week.

Implementation notes
* "At least 260 sessions" means a stock must have a positive, non-NaN close on
  all 260 rows of the window (lookback = 260); stocks with any NaN in the
  window are dropped.
* Daily log returns are the last 250 diffs of log closes. The overlapping 5-day
  log returns are the rolling 5-day sums of those daily returns (246 values).
  Both variances use ddof=1. A stock with zero daily variance has no defined
  VR and is not eligible.
* Tail size k = round(0.2 * N_eligible), at least 1, with round half up
  (N >= 50, so k >= 10 and the two tails never overlap).
* Ties in the 5-day return are broken by ticker (alphabetical) for determinism.
* Stocks not named in the returned dict get weight 0, so every week the book
  is fully reset; the forced first decision (not a week-end) is treated like
  any other decision.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HISTORY = 260
VR_WINDOW = 250
VR_LAG = 5
RET_DAYS = 5
TAIL = 0.20
SIDE_WEIGHT = 0.5
MIN_ELIGIBLE = 50


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "W"
    lookback = HISTORY

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < HISTORY:
            return {}
        window = prices.iloc[-HISTORY:]
        ok = window.notna().all() & (window > 0).all()
        p = window.loc[:, ok[ok].index]
        if p.shape[1] < MIN_ELIGIBLE:
            return {}

        daily = np.log(p).diff().iloc[-VR_WINDOW:]
        multi = daily.rolling(VR_LAG).sum().iloc[VR_LAG - 1:]
        var1 = daily.var(ddof=1)
        var5 = multi.var(ddof=1)
        valid = var1 > 0
        vr = (var5[valid] / (VR_LAG * var1[valid])).dropna()
        eligible = vr[vr < 1.0].index
        n = len(eligible)
        if n < MIN_ELIGIBLE:
            return {}

        ret5 = (p.iloc[-1] / p.iloc[-1 - RET_DAYS] - 1.0)[eligible]
        ret5 = ret5[np.isfinite(ret5)].sort_index(kind="mergesort")
        n = len(ret5)
        if n < MIN_ELIGIBLE:
            return {}
        ranked = ret5.sort_values(kind="mergesort")

        k = max(1, int(math.floor(TAIL * n + 0.5)))
        losers = ranked.index[:k]
        winners = ranked.index[-k:]
        out: dict[str, float] = {}
        for t in losers:
            out[str(t)] = SIDE_WEIGHT / k
        for t in winners:
            out[str(t)] = -SIDE_WEIGHT / k
        return out
