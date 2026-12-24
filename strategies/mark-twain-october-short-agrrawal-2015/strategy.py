"""Mark Twain effect: short SPY in October.

Paper: Agrrawal, P. and Skaves, M. (2015), "Seasonality in Stock and Bond ETFs
(2001-2014): The Months Are Getting Mixed Up but Santa Delivers on Time",
The Journal of Investing 24(3), 129-. doi:10.3905/joi.2015.24.3.129

Rules (meta.json "rules"):
1. Decisions are made at month-end on the last NYSE session of each month,
   using SPY's adjusted close; trades fill at the next session's close as the
   engine does.
2. On the last session of September, set the SPY weight to -1.0 (full short).
3. On the last session of October, set the SPY weight to 0.
4. For all other month-ends, hold weight 0 (cash, earning nothing).
5. Expected time in the market is about 1 month in 12, always short.

Implementation notes
* The signal depends only on the calendar (ctx.date and ctx.is_month_end); no
  prices are used, so lookback is kept small.
* The engine's one forced initial decision is not a month-end (it falls in late
  December). It gets weight 0, as rule 4 gives for every decision that is not
  the last session of September.
* With the engine's one-session execution lag, the short is opened at the close
  of the first session of October and closed at the close of the first session
  of November.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT_MONTH_DECISION = 9  # decide at the end of September to be short in October
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.is_month_end and ctx.date.month == SHORT_MONTH_DECISION:
            return {"SPY": SHORT_WEIGHT}
        return {"SPY": 0.0}
