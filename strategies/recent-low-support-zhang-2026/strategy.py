"""Recent 20-day low support bounce.

Paper: Zhang, H. (2026), "Testing the Premises Behind Popular Technical-Analysis
Scripts under Pre-Registration", arXiv:2612.02302.

Rules (meta.json "rules"):
1. Universe: on each daily decision date, the stocks that are members of the
   S&P 500 on that date (columns provided by the engine). A stock needs at least
   21 valid closes in the window to be eligible.
2. For each eligible stock, let L be the minimum adjusted close over the last 20
   sessions, including today, and let k be the number of sessions since that
   minimum was set (k = 0 if today's close is the minimum; if there are ties,
   use the most recent occurrence).
3. Signal: a stock qualifies if k <= 2 (the 20-day low was set today or in the
   previous two sessions) and today's close <= 1.02 * L. Because L is the
   minimum, this means today's close lies between L and L + 2%.
4. Weights: give each qualifying stock an equal weight of 1/N, where N is the
   number of qualifying stocks, capped at 10% of NAV per stock. Any capital left
   over (when fewer than 10 stocks qualify, or when none qualify) stays in cash
   at 0%. All other stocks get weight 0.
5. The portfolio is fully recomputed every session, so each position is held
   for one session unless the stock qualifies again. The strategy is long-only
   and gross exposure is at most 100%.

Implementation notes
* A stock is eligible when it has at least 21 non-NaN closes in the window and
  no NaN among its last 20 closes (the ones that define L and k).
* k is found by taking argmin over the last 20 closes in reverse order; argmin
  returns the first occurrence, which is the most recent one in time.
* When no stock qualifies the strategy returns {} (all cash), never "no change",
  so stocks held from the previous session are always sold.
* lookback = 30 sessions comfortably holds the 21 closes required.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LOW_WINDOW = 20
MIN_VALID = 21
MAX_AGE = 2
PROXIMITY = 0.02
MAX_WEIGHT = 0.10


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < MIN_VALID:
            return {}
        window = prices.iloc[-LOW_WINDOW:]
        eligible = (prices.notna().sum() >= MIN_VALID) & window.notna().all()
        cols = [c for c in prices.columns if bool(eligible[c])]
        if not cols:
            return {}

        arr = window[cols].to_numpy(dtype=float)
        rev = arr[::-1]                      # row 0 = today
        k = np.argmin(rev, axis=0)           # first occurrence = most recent low
        low = rev.min(axis=0)
        close = rev[0]
        qualifies = (k <= MAX_AGE) & (close <= (1.0 + PROXIMITY) * low)

        picks = sorted(c for c, q in zip(cols, qualifies) if bool(q))
        if not picks:
            return {}
        w = min(1.0 / len(picks), MAX_WEIGHT)
        return {c: float(w) for c in picks}
