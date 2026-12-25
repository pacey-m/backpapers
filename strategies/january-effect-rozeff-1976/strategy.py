"""January effect: hold small stocks only in January.

Paper: Rozeff, M. S. and Kinney, W. R. (1976), "Capital market seasonality: The
case of stock returns", Journal of Financial Economics 3, 379-402.
doi:10.1016/0304-405x(76)90028-3

Rules (meta.json "rules"):
1. The only instrument is IWM. The rule is evaluated at the close of every NYSE
   session.
2. On decision session t, work out the date of the second NYSE session after t
   (t+2) from the exchange calendar, not from future prices. Because orders fill
   at the close of t+1, the position chosen on t first earns the return of
   session t+2.
3. If session t+2 falls in January, set the IWM weight to 1.0 (100% of NAV).
   Otherwise set it to 0.
4. As a result, the purchase is filled at the close of the last session of
   December and the sale at the close of the last session of January, so the
   position earns every January daily return.
5. To find future sessions, treat weekdays as sessions except these holidays:
   Christmas (25 December, observed on Friday the 24th if it falls on Saturday,
   or Monday the 26th if on Sunday), New Year's Day (1 January, observed on
   Monday 2 January if it falls on Sunday, with no substitute day if it falls on
   Saturday) and Martin Luther King Jr. Day (third Monday of January).
6. All capital not in IWM is held as cash earning nothing. The strategy is
   expected to be out of the market about 11 months of every 12.

Implementation notes
* The target depends only on the decision date, so no price history is used and
  no state is kept. The same target is returned on consecutive sessions.
* Only the holidays listed in rule 5 are applied. Other NYSE holidays and
  unscheduled closures are ignored.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SESSIONS_AHEAD = 2
TARGET_MONTH = 1
WEIGHT = 1.0

MONDAY = 0
FRIDAY = 4
SATURDAY = 5


def _is_holiday(day: pd.Timestamp) -> bool:
    """True if the weekday ``day`` is one of the holidays listed in rule 5."""
    if day.month == 12:
        return (
            day.day == 25
            or (day.day == 24 and day.day_of_week == FRIDAY)
            or (day.day == 26 and day.day_of_week == MONDAY)
        )
    if day.month == 1:
        new_year = day.day == 1 or (day.day == 2 and day.day_of_week == MONDAY)
        mlk_day = day.day_of_week == MONDAY and 15 <= day.day <= 21
        return new_year or mlk_day
    return False


def _session_after(date: pd.Timestamp, count: int) -> pd.Timestamp:
    """Date of the ``count``-th session after ``date``, from the calendar rules."""
    day = date
    found = 0
    while found < count:
        day = day + pd.Timedelta(days=1)
        if day.day_of_week < SATURDAY and not _is_holiday(day):
            found += 1
    return day


class Strategy(BaseStrategy):
    universe = ["IWM"]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        first_return_day = _session_after(ctx.date, SESSIONS_AHEAD)
        return {"IWM": WEIGHT if first_return_day.month == TARGET_MONTH else 0.0}
