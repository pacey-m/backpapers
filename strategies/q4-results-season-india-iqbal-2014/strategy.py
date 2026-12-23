"""Indian Q4 results-season long (April-May) proxy.

Paper: Iqbal (2014), "Seasonal Analysis of Abnormal Returns after Quarterly
Earnings Announcements", International Journal of Accounting and Financial
Reporting 4(2). doi:10.5296/ijafr.v4i2.6622

Rules (meta.json "rules"):
1. Universe: INDA only; the rest of the capital stays in cash, which earns
   nothing.
2. Rebalance monthly on the last session of each month.
3. On the last session of March and of April, set the INDA weight to 1.0. This
   holds the position through April and May.
4. On the last session of every other month (including May), set the INDA
   weight to 0.
5. The strategy is expected to be out of the market about 10 of 12 months, and
   in the market only in April and May.
6. Trades execute at the next session's close per the engine.

Implementation notes
* The signal depends only on the calendar month of the decision date
  (ctx.date): March or April -> 1.0, any other month -> 0.0. Prices are not used.
* The engine's one forced initial decision (two sessions before OOS_START, in
  late December) is not a month-end; its month is December, so it sets 0, which
  matches rule 4.
* lookback is kept small because no price history is needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "INDA"
LONG_MONTHS = (3, 4)  # decide at the end of March and April -> hold April and May
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["INDA"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        in_season = ctx.date.month in LONG_MONTHS
        return {TICKER: WEIGHT if in_season else 0.0}
