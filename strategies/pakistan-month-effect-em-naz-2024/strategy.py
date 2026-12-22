"""Pakistan month-of-year pattern (long Apr/Jul, short May/Jun) on EEM.

Paper: Naz, F., Lutfullah, T. and Zahra, K. (2024), "COVID-19 and Seasonality
in Monthly Returns: a Firm Level Analysis of PSX", Zagreb International Review
of Economics & Business 27(1), 201-229. doi:10.2478/zireb-2024-0010

Rules (meta.json "rules"):
1. Decide at the last session of each month for the following calendar month.
2. If the next month is April or July, set the EEM weight to +1.0.
3. If the next month is May or June, set the EEM weight to -1.0.
4. For any other next month (Jan, Feb, Mar, Aug, Sep, Oct, Nov, Dec), hold no
   position (weight 0); cash earns nothing.
5. The strategy is out of the market (flat) in 8 of 12 months and short in
   2 of 12 months.

Implementation notes
* The "next month" is the calendar month of the next session after the
  decision date t. At a month-end (sessions_left_in_month == 0) that is t's
  month + 1 (December rolls over to January). The engine's one forced initial
  decision, two sessions before OOS_START, is not a month-end; there the next
  session is in the same month, so that month's rule applies.
* The order executes at the close of the next session (the first session of
  the new month), so each holding period runs from that close to the close of
  the first session of the following month: an approximation of calendar
  monthly returns.
* The signal uses only the calendar; prices are not used. lookback is minimal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EEM"
LONG_MONTHS = (4, 7)
SHORT_MONTHS = (5, 6)
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["EEM"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month = int(ctx.date.month)
        if ctx.sessions_left_in_month == 0:
            next_month = month % 12 + 1
        else:
            next_month = month
        if next_month in LONG_MONTHS:
            return {TICKER: LONG_WEIGHT}
        if next_month in SHORT_MONTHS:
            return {TICKER: SHORT_WEIGHT}
        return {TICKER: 0.0}
