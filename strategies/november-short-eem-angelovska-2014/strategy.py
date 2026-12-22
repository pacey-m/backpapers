"""Short the November dip in emerging markets.

Paper: Angelovska, J. (2014), "Month Related Seasonality on the Macedonian
Stock Market", Business and Economics Research Journal 5(1).

Rules (meta.json "rules"):
1. Decide at each month-end session using the calendar month of that date.
2. If the decision date falls in October (the last session of October), set
   the EEM weight to -1.0 (short) for the whole of November.
3. At every other month-end, including the end of November, set the EEM
   weight to 0 (cash, earning nothing).
4. The strategy is therefore short about one month a year and flat for the
   other eleven months; trades execute at the next session's close.

Implementation notes
* The signal depends only on the calendar month of ctx.date; prices are not
  used.
* The engine makes one forced first decision two sessions before the start of
  reporting, which is not a month-end. It gets the same rule: short only if its
  calendar month is October, otherwise flat. In practice that date falls in
  late December, so the strategy starts flat.
* lookback is kept small because no price history is needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT_MONTH_DECISION = 10  # decide in October -> short during November
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["EEM"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.date.month == SHORT_MONTH_DECISION:
            return {"EEM": SHORT_WEIGHT}
        return {"EEM": 0.0}
