"""Vietnam Tuesday-to-Friday weekday seasonality.

Paper: Luu, C. T., Pham, C. H. and Pham, L. (2016), "Seasonality Effect on the
Vietnamese Stock Exchange", International Journal of Financial Research 7(3),
28-40. doi:10.5430/ijfr.v7n3p28

Rules (meta.json "rules"):
1. Trade only VNM, with a weight of either 1.0 (long) or 0.0 (cash). There are
   no shorts and no leverage.
2. Decide each session at the close, using the weekday of the decision date.
3. If the decision date is a Monday, Tuesday or Wednesday, set the target weight
   to 1.0. Because trades execute at the next session close, this means
   entering at Tuesday's close and holding through Wednesday and Thursday.
4. If the decision date is a Thursday or a Friday, set the target weight to 0.0.
   A Thursday decision fills at Friday's close and so closes the position at
   the end of Friday.
5. If a holiday shifts the sessions, use the calendar weekday of the decision
   date. If Thursday is not a session, the Wednesday decision stays at 1.0, so
   make the Wednesday weight 0.0 when the next session is a Friday or later.
6. The strategy is in the market about 60% of the time and in cash (earning
   nothing) the rest of the time.

Implementation notes
* The weekday is ``ctx.date.day_of_week`` (Monday = 0). The weight depends only
  on the calendar, so the same target is returned every session; holding 1.0
  of NAV with no cash needs no trade from one day to the next.
* Rule 5: ``ctx`` does not give the next session's date, so a Wednesday decision
  checks whether the following Thursday is a scheduled NYSE holiday, from the
  published holiday rules that can fall on a Thursday: New Year's Day (Jan 1),
  Juneteenth (Jun 19, from 2022), Independence Day (Jul 4), Thanksgiving (fourth
  Thursday of November) and Christmas (Dec 25). If it is, the next session is a
  Friday or later and the Wednesday weight is 0.0. Unscheduled closures (such as
  the national day of mourning on Thursday 2025-01-09) are not in these rules
  and are not detected.
* The strategy starts flat: the first decision returns the calendar target for
  its own date, and nothing is held before it.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "VNM"
LONG = 1.0
FLAT = 0.0
LONG_DAYS = (0, 1, 2)  # Monday, Tuesday, Wednesday
WEDNESDAY = 2


def _is_thursday_holiday(day: pd.Timestamp) -> bool:
    """True if ``day`` (a Thursday) is a scheduled NYSE full-day holiday."""
    month, dom, year = day.month, day.day, day.year
    if month == 1 and dom == 1:
        return True
    if month == 6 and dom == 19 and year >= 2022:
        return True
    if month == 7 and dom == 4:
        return True
    if month == 11 and 22 <= dom <= 28:  # fourth Thursday of November
        return True
    if month == 12 and dom == 25:
        return True
    return False


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        today = pd.Timestamp(ctx.date)
        weekday = int(today.day_of_week)
        if weekday not in LONG_DAYS:
            return {TICKER: FLAT}
        if weekday == WEDNESDAY:
            thursday = today.normalize() + pd.Timedelta(days=1)
            if _is_thursday_holiday(thursday):
                return {TICKER: FLAT}
        return {TICKER: LONG}
