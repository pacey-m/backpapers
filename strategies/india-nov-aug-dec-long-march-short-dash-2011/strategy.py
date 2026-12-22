"""Indian month-of-year effect: long Aug/Nov/Dec, short March.

Paper: Dash, M., Sabharwal, M. and Dutta, A. (2011), "Seasonality and Market
Crashes in Indian Stock Markets", Asian Journal of Finance & Accounting 3(1),
E11. doi:10.2139/ssrn.1785112

Rules (meta.json "rules"):
1. Decide on the last NYSE session of each month. The target month is the next
   calendar month.
2. If the target month is August, November or December, target weight in
   INDA = +1.0.
3. If the target month is March, target weight in INDA = -1.0 (short).
4. For every other target month (Jan, Feb, Apr, May, Jun, Jul, Sep, Oct),
   target weight = 0 (cash, no interest).
5. The strategy is therefore long about 3 months a year, short about 1 month,
   and flat about 8 months.
6. Trades execute at the next session close, so the position starts one
   session after month-end.

Implementation notes
* On a month-end decision date the target month is the calendar month after
  ctx.date, i.e. the month of the next session.
* The engine's one forced initial decision (two sessions before OOS_START) is
  not a month-end. There the next session is still in the current month, so the
  target month is taken to be the current month: the month the position will
  be held in until the next month-end decision. This follows the extraction
  note ("the calendar month of the next session").
* The signal uses only the calendar; prices are not used, so lookback is small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "INDA"
LONG_MONTHS = (8, 11, 12)
SHORT_MONTHS = (3,)
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["INDA"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month = ctx.date.month
        if ctx.is_month_end:
            target = month % 12 + 1  # next calendar month
        else:
            target = month  # forced first decision: next session is in this month
        if target in LONG_MONTHS:
            return {TICKER: LONG_WEIGHT}
        if target in SHORT_MONTHS:
            return {TICKER: SHORT_WEIGHT}
        return {TICKER: 0.0}
