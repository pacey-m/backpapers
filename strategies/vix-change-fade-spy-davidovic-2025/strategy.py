"""VIX-change contrarian on SPY.

Paper: Davidovic, M. and McCleary, J. (2025), "News Sentiment and Stock Market
Dynamics: A Machine Learning Investigation", Journal of Risk and Financial
Management 18(8), 412. doi:10.3390/jrfm18080412

Rules (meta.json "rules"):
1. Decide once a day, on every NYSE session close.
2. Compute the one-day change in the VIX: the close of ^VIX today divided by
   yesterday's close, minus 1.
3. If the VIX change is greater than 0, set the SPY weight to +1.0 (long).
4. If the VIX change is less than 0, set the SPY weight to -1.0 (short).
5. If the change is exactly 0, keep the previous SPY weight.
6. The ^VIX weight is always 0.
7. The position is held until the next daily decision. The engine fills the
   trade at the next session's close. The strategy is always invested, long or
   short, with no cash.

Implementation notes
* rebalance = "D": weights() runs on every session. On a non-zero VIX change
  the SPY weight is set to exactly +1.0 or -1.0. This is the literal reading of
  rules 3-4, so a position that has drifted from +/-1 since the last decision
  is reset to +/-1 at that decision, which may trade a little.
* On a zero VIX change, or when either of the last two ^VIX closes is missing,
  zero or non-finite, SPY gets the value None. The engine then keeps the
  current position untouched (rule 5).
* Edge case: if that happens on the very first decision, no position exists
  yet, so "keep" means SPY stays flat until the first non-zero VIX change.
* ^VIX is a signal only and always gets weight 0.0. Gross exposure is 1.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = "SPY"
SIGNAL = "^VIX"
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "^VIX"]
    rebalance = "D"
    lookback = 10

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None]:
        keep: dict[str, float | None] = {TRADED: None, SIGNAL: 0.0}
        vix = prices[SIGNAL]
        if len(vix) < 2:
            return keep
        today = float(vix.iloc[-1])
        yesterday = float(vix.iloc[-2])
        if not (math.isfinite(today) and math.isfinite(yesterday)) or yesterday == 0.0:
            return keep
        change = today / yesterday - 1.0
        if change > 0.0:
            return {TRADED: LONG_WEIGHT, SIGNAL: 0.0}
        if change < 0.0:
            return {TRADED: SHORT_WEIGHT, SIGNAL: 0.0}
        return keep
