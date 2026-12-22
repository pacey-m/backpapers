"""Sell in May in election years only.

Paper: Waggle, D. and Agrrawal, P. (2018), "Is the 'sell in May and go away'
adage the result of an election-year effect?", Managerial Finance.
doi:10.1108/mf-12-2017-0505

Rules (meta.json "rules"):
1. At the last session of each month, determine the next calendar month m and
   its year y.
2. If m is May, June, July, August, September or October AND y is an even year
   (US election year), set the SPY weight to -1.0.
3. In every other case (November-April of any year, and May-October of odd
   years), set the SPY weight to +1.0.
4. Trades execute at the next session's close under the engine rules. Expected
   time short: about 25% of months (6 of 24); never in cash.

Implementation notes
* The next calendar month is taken from ctx.date: December rolls over to
  January of the following year. For example, the April 2020 month-end gives
  May 2020, so the weight is -1.0.
* The engine makes one forced first decision two sessions before 2018-01-01,
  which is not a month-end. The same rule applies there: the month after
  ctx.date is January 2018, so the weight is +1.0.
* The signal uses only the calendar, so prices are not read. lookback is kept
  small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT_MONTHS = {5, 6, 7, 8, 9, 10}
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month = ctx.date.month
        next_month = month % 12 + 1
        next_year = ctx.date.year + (1 if month == 12 else 0)
        if next_month in SHORT_MONTHS and next_year % 2 == 0:
            return {"SPY": SHORT_WEIGHT}
        return {"SPY": LONG_WEIGHT}
