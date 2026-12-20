"""Hold Wednesday-to-Friday, skip Monday-Tuesday (day-of-week effect).

Paper: Thushara, S. C. and Perera, P. (2014), "Day of the Week Effect of Stock
Returns: Empirical Evidence from Colombo Stock Exchange", Kelaniya Journal of
Management 1(2), 16-27. doi:10.4038/kjm.v1i2.6451

Rules (meta.json "rules"):
1. Decisions are made daily at the close, using the weekday of the decision date.
2. Target weight for SPY is 1.0 if the decision date is a Monday, Tuesday or
   Wednesday; otherwise (Thursday or Friday) it is 0.
3. Because trades fill at the next session's close, this means buying at
   Tuesday's close and selling at Friday's close. The position therefore earns
   the Wednesday, Thursday and Friday close-to-close returns.
4. If a holiday shifts the sessions, use the calendar weekday of the decision
   date as stated. The position is cash about 40% of the time (Friday close to
   Tuesday close).
5. No leverage, no shorts. Cash earns nothing.

Implementation notes
* The weekday comes from ctx.date.day_of_week (Monday = 0 ... Friday = 4).
* The full target is returned every session, as the rules state. With SPY as
  the only holding, a 100% position stays at 100% as prices move, so re-sending
  1.0 causes no extra trades.
* Prices are not needed; lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_WEEKDAYS = (0, 1, 2)  # Monday, Tuesday, Wednesday decision dates
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weekday = int(ctx.date.day_of_week)
        return {"SPY": LONG_WEIGHT if weekday in LONG_WEEKDAYS else 0.0}
