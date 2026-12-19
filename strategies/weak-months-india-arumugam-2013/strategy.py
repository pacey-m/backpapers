"""Indian equity weak-month calendar rule (March, April, October).

Paper: Arumugam, A. (2013), "Stock Market Seasonality- Time Varying Volatility
In The Emerging Indian Stock Market", IOSR Journal of Business and Management
9(6), 87-103. doi:10.9790/487x-09687103

Rules (meta.json "rules"):
1. At each month-end (last NYSE session of the month), look at the calendar
   month that is about to start.
2. If the coming month is March, April or October, set the INDA weight to
   -1.0 (short).
3. For any other coming month, set the INDA weight to +1.0 (long).
4. The rule holds the position for the whole month and rebalances only at
   month-end. Trades execute at the next session's close, per the engine.
5. The strategy is short about 25% of the time (3 of 12 months) and long the
   rest.

Implementation notes
* The coming month is the month after ctx.date (December rolls to January).
* The engine's one forced initial decision (two sessions before OOS_START) is
  not a month-end. Its trade fills inside the current month, so there the
  current month is used as the "coming" month. Every later decision is a
  month-end and uses the next month.
* The rule needs no price history, so lookback is minimal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WEAK_MONTHS = {3, 4, 10}
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["INDA"]
    rebalance = "M"
    lookback = 2

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month = int(ctx.date.month)
        if ctx.is_month_end:
            month = month % 12 + 1
        weight = SHORT_WEIGHT if month in WEAK_MONTHS else LONG_WEIGHT
        return {"INDA": float(weight)}
