"""SAD hemisphere seasonal spread (northern vs southern country ETFs).

Paper: Lo, K. and Wu, S. S. (2017), "The Impact of Seasonal Affective Disorder
on Financial Analysts", The Accounting Review. doi:10.2308/accr-51953

Rules (meta.json "rules"):
1. Decide at each month-end (last session of the month) for the following
   month. Let m be the calendar month of the next holding period.
2. If m is in October-March (inclusive): long the northern basket (EWC, EWD,
   EWU, EWG), each with weight +0.125, and short the southern basket (EWA, EZA,
   EWZ, ECH), each with weight -0.125. Net exposure is 0 and gross exposure is 1.0.
3. If m is in April-September: reverse the positions, with the southern basket
   long (+0.125 each) and the northern basket short (-0.125 each).
4. No signals other than the calendar month are used, and no cash is held
   beyond the net-zero structure.

Implementation notes
* On a month-end decision, m is the calendar month after ctx.date. The engine's
  one forced initial decision (two sessions before OOS_START) is not a
  month-end; there the next holding period begins in the current month, so m
  is ctx.date's own month (late December, so the October-March regime either
  way).
* As noted in the extraction step, nothing is traded (None) if any ticker lacks
  a price on the decision date. The engine normally guarantees full prices, so
  this is only a safeguard.
* The positions are re-set to exactly +/-0.125 at every month-end, which also
  rebalances any drift from the previous month.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

NORTH = ["EWC", "EWD", "EWU", "EWG"]
SOUTH = ["EWA", "EZA", "EWZ", "ECH"]
LEG_WEIGHT = 0.125
NORTH_LONG_MONTHS = {10, 11, 12, 1, 2, 3}


class Strategy(BaseStrategy):
    universe = ["EWC", "EWD", "EWU", "EWG", "EWA", "EZA", "EWZ", "ECH"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        last = prices.iloc[-1]
        for t in self.universe:
            if t not in prices.columns:
                return None
            value = float(last[t])
            if not math.isfinite(value) or value <= 0.0:
                return None

        month = ctx.date.month
        if ctx.is_month_end:
            month = month % 12 + 1  # calendar month of the next holding period

        sign = 1.0 if month in NORTH_LONG_MONTHS else -1.0
        out: dict[str, float] = {}
        for t in NORTH:
            out[t] = sign * LEG_WEIGHT
        for t in SOUTH:
            out[t] = -sign * LEG_WEIGHT
        return out
