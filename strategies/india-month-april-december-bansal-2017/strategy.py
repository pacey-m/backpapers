"""India month-of-year seasonality (April and December long).

Paper: Bansal, V. P. (2017), "The Effect of Seasonality over Stock Exchanges in
India", Journal of Business Management and Information Systems.
doi:10.48001/jbmis.2017.0401008

Rules (meta.json "rules"):
1. At each month-end (last NYSE session of the month), look at the calendar
   month that is about to start.
2. If the next month is April or December, set the INDA weight to 1.0;
   otherwise set it to 0 (cash, no interest).
3. Concretely, hold INDA from the last session of March through the last
   session of April, and from the last session of November through the last
   session of December.
4. No leverage and no shorts. The strategy is expected to be in the market
   about 2 months in 12 and out about 83% of the time.

Implementation notes
* On a month-end decision date the "month about to start" is the calendar
  month after ctx.date. The order executes at the next session's close, so
  INDA is bought just after the last session of March or November and sold
  just after the last session of April or December, as rule 3 describes.
* The engine's one forced initial decision (two sessions before OOS_START) is
  not a month-end. There no new month is about to start, so the simplest
  reading is used: the month being held is the current calendar month (in
  practice December 2017, so INDA is held until the December month-end).
* The signal uses only the calendar; prices are not needed, so lookback is
  kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_MONTHS = (4, 12)  # April and December
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["INDA"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month = int(ctx.date.month)
        if ctx.is_month_end:
            month = month % 12 + 1  # the calendar month about to start
        return {"INDA": WEIGHT if month in LONG_MONTHS else 0.0}
