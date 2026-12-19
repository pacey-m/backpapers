"""Monday effect in an emerging-market ETF (day-of-week anomaly).

Paper: Jebran, K. and Chen, S. (2017), "Examining anomalies in Islamic equity
market of Pakistan", Journal of Sustainable Finance & Investment.
doi:10.1080/20430795.2017.1289455

Rules (meta.json "rules"):
1. Instrument: EEM, long only. Daily decision (D). The engine fills each
   decision at the next session's close.
2. Each week, find the second-to-last NYSE session of that week (normally
   Thursday). On that decision date set the EEM weight to 1.0.
3. On every other decision date set the EEM weight to 0 (cash, no interest).
   This includes the last session of the week (normally Friday), whose order
   fills at the following Monday close.
4. Effect: the position is bought at Friday's close and sold at Monday's close,
   so it earns the Monday session return. It is invested about 20% of the time
   and in cash about 80%.
5. If a holiday shortens the week, still use the second-to-last session of the
   week as the long decision date.

Implementation notes
* The decision date t is the second-to-last session of its week when exactly
  one NYSE session remains after t in the same Monday-Friday week. ``prices``
  ends at t, so the remaining sessions are found from the published NYSE
  holiday schedule, coded here as rules (New Year's Day, MLK Day, Presidents'
  Day, Good Friday, Memorial Day, Juneteenth from 2022, Independence Day, Labor
  Day, Thanksgiving, Christmas, with NYSE weekend-observance rules) plus the
  known unscheduled closures of 2018-12-05 and 2025-01-09. A closure announced
  only after t (e.g. a future national day of mourning) cannot be anticipated.
* Weights are sent every day (1.0 or 0.0); re-sending an unchanged weight
  trades nothing. No price history is needed beyond the decision date.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EEM"
LONG_WEIGHT = 1.0
SPECIAL_CLOSURES = {pd.Timestamp("2018-12-05"), pd.Timestamp("2025-01-09")}


def _easter(year: int) -> pd.Timestamp:
    """Gregorian Easter Sunday (anonymous Gregorian algorithm)."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = (h + l - 7 * m + 114) % 31 + 1
    return pd.Timestamp(year=year, month=month, day=day)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def _last_weekday(year: int, month: int, day: int, weekday: int) -> pd.Timestamp:
    last = pd.Timestamp(year=year, month=month, day=day)
    return last - pd.Timedelta(days=(last.day_of_week - weekday) % 7)


def _observed(date: pd.Timestamp) -> pd.Timestamp:
    """Saturday holiday -> Friday, Sunday holiday -> Monday."""
    if date.day_of_week == 5:
        return date - pd.Timedelta(days=1)
    if date.day_of_week == 6:
        return date + pd.Timedelta(days=1)
    return date


def _nyse_holidays(year: int) -> set[pd.Timestamp]:
    days = set()
    new_year = pd.Timestamp(year=year, month=1, day=1)
    if new_year.day_of_week == 6:
        days.add(new_year + pd.Timedelta(days=1))
    elif new_year.day_of_week < 5:
        days.add(new_year)  # NYSE does not close Friday when Jan 1 is a Saturday
    days.add(_nth_weekday(year, 1, 0, 3))  # Martin Luther King Jr. Day
    days.add(_nth_weekday(year, 2, 0, 3))  # Presidents' Day
    days.add(_easter(year) - pd.Timedelta(days=2))  # Good Friday
    days.add(_last_weekday(year, 5, 31, 0))  # Memorial Day
    if year >= 2022:
        days.add(_observed(pd.Timestamp(year=year, month=6, day=19)))  # Juneteenth
    days.add(_observed(pd.Timestamp(year=year, month=7, day=4)))  # Independence Day
    days.add(_nth_weekday(year, 9, 0, 1))  # Labor Day
    days.add(_nth_weekday(year, 11, 3, 4))  # Thanksgiving
    days.add(_observed(pd.Timestamp(year=year, month=12, day=25)))  # Christmas
    return days


def _is_session(date: pd.Timestamp) -> bool:
    if date.day_of_week >= 5 or date in SPECIAL_CLOSURES:
        return False
    return date not in _nyse_holidays(date.year)


def _sessions_left_in_week(date: pd.Timestamp) -> int:
    """NYSE sessions after ``date`` up to and including Friday of its week."""
    count = 0
    for offset in range(1, 5 - date.day_of_week):
        if _is_session(date + pd.Timedelta(days=offset)):
            count += 1
    return count


class Strategy(BaseStrategy):
    universe = ["EEM"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        today = pd.Timestamp(ctx.date).normalize()
        if today.tzinfo is not None:
            today = today.tz_localize(None)
        long_day = _sessions_left_in_week(today) == 1
        return {TICKER: LONG_WEIGHT if long_day else 0.0}
