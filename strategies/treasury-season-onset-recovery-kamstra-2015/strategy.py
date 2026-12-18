"""Treasury seasonal cycle: long in autumn, short in spring (onset/recovery).

Paper: Kamstra, M. J., Kramer, L. A. and Levi, M. D. (2015), "Seasonal
Variation in Treasury Returns", Critical Finance Review 4(1), 45-115.
doi:10.1561/104.00000021

Rules (meta.json "rules"):
1. Universe: ZN=F, ZB=F and ZF=F (front contracts), equal-weighted across the
   three.
2. Decide at each month-end session for the next calendar month; trades execute
   at the next session's close per the engine.
3. The month being entered is called M. The target total weight for the three
   futures combined is set by M.
4. Long months, +1.0 total weight (one third in each future): September,
   October, November, December.
5. Short months, -1.0 total weight (one third short in each future): March,
   April, May.
6. Neutral months, weight 0: January, February, June, July, August.
7. Because the rule is neutral or short in 8 of 12 months, it is out of the long
   side about two thirds of the time.
8. Per-future weight is the total weight divided by 3. Gross exposure never
   exceeds 1.0.

Implementation notes
* No price signal is used; the calendar alone sets the weights.
* At a month-end decision, M is the calendar month after the decision date.
* The engine's one forced initial decision (two sessions before OOS_START) is
  not a month-end. Its trade executes inside the current month, so there M is
  taken to be the decision date's own month (simplest reading).
* If any of the three futures has no price on the decision date, the decision
  is skipped (return None, keep current positions).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["ZN=F", "ZB=F", "ZF=F"]
LONG_MONTHS = {9, 10, 11, 12}
SHORT_MONTHS = {3, 4, 5}
TOTAL_LONG = 1.0
TOTAL_SHORT = -1.0


class Strategy(BaseStrategy):
    universe = ["ZN=F", "ZB=F", "ZF=F"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) == 0:
            return None
        last = prices.iloc[-1]
        for t in TICKERS:
            if t not in prices.columns:
                return None
            v = last[t]
            if v is None or not math.isfinite(float(v)):
                return None

        month = ctx.date.month
        if ctx.is_month_end:
            month = month % 12 + 1  # the calendar month being entered

        if month in LONG_MONTHS:
            total = TOTAL_LONG
        elif month in SHORT_MONTHS:
            total = TOTAL_SHORT
        else:
            total = 0.0

        per_future = float(total / len(TICKERS))
        return {t: per_future for t in TICKERS}
