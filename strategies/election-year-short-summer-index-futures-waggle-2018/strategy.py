"""Election-year summer short on US index futures.

Paper: Waggle, D. and Agrrawal, P. (2018), "Is the 'sell in May and go away'
adage the result of an election-year effect?", Managerial Finance.
doi:10.1108/mf-12-2017-0505

Rules (meta.json "rules"):
1. Universe: ES=F, NQ=F and RTY=F, each with a weight of magnitude 1/3, so
   gross exposure is 1.0.
2. Rebalance on the last session of each month. The weights set then apply to
   the following calendar month (execution at the next session's close).
3. Let N be the calendar month that follows the decision date and Y its
   calendar year.
4. If N is any of May, June, July, August, September or October AND Y is an
   even year, set all three weights to -1/3 (short).
5. In every other case (November to April of any year, and all months of odd
   years) set all three weights to +1/3 (long).
6. No other signal, stop or leverage. The position is short about 6 months in
   every second year, i.e. about 25% of the time.

Implementation notes
* The signal is purely calendar-based: N is the calendar month after
  ctx.date (a December decision gives January of the next year, which is long).
  Prices are not used, so back-adjustment of the futures does not matter.
* The engine's one forced initial decision (two sessions before OOS_START) is
  not a month-end; the same rule is applied to it, using the calendar month
  after that date (simplest reading).
* Weights are notional exposure; futures need no cash and pay no borrow.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LEG = 1.0 / 3.0
SHORT_MONTHS = {5, 6, 7, 8, 9, 10}


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "RTY=F"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month = ctx.date.month
        next_month = month % 12 + 1
        next_year = ctx.date.year + (1 if month == 12 else 0)
        short = next_month in SHORT_MONTHS and next_year % 2 == 0
        w = -LEG if short else LEG
        return {t: float(w) for t in self.universe}
