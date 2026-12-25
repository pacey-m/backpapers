"""Turn-of-the-month effect on the Dow.

Paper: Lakonishok, J. and Smidt, S. (1988), "Are Seasonal Anomalies Real? A
Ninety-Year Perspective", Review of Financial Studies 1(4), 403-425.
doi:10.1093/rfs/1.4.403

Rules (meta.json "rules"):
1. The instrument is DIA. The strategy is either 100% long DIA or 100% in cash.
   It is never short or leveraged.
2. The holding window of each month boundary is four NYSE sessions: the last
   session of a month (day -1) and the first three sessions of the following
   month (days +1, +2, +3).
3. The strategy is evaluated at every daily close. Because a trade executes at
   the next session's close, the target set on session t earns the return of
   session t+2 (from the close of t+1 to the close of t+2).
4. On session t, find the second scheduled NYSE session after t. If that session
   is in the holding window (it is the last session of its month, or one of the
   first three sessions of its month), set the DIA weight to 1.0; otherwise set
   it to 0.
5. In effect, DIA is bought at the close of the second-to-last session of each
   month and sold at the close of the third session of the next month.
6. Future sessions are determined from the standard NYSE holiday calendar
   computed by rule, never from future prices: weekends, New Year's Day, Martin
   Luther King Jr. Day, Washington's Birthday, Good Friday, Memorial Day,
   Juneteenth (from 2022), Independence Day, Labor Day, Thanksgiving and
   Christmas, with the exchange's usual weekend-observance rules.
7. The position is out of the market about 80% of the time (about 4 of every 21
   sessions are invested).

Implementation notes
* A holiday on a Sunday is observed on the Monday and one on a Saturday on the
  preceding Friday. The exception is New Year's Day on a Saturday, which is not
  observed on 31 December.
* Unscheduled closures (such as 2018-12-05 and 2025-01-09) count as ordinary
  scheduled sessions, because they could not be forecast from the calendar.
* A session's position in its month is counted over the full scheduled calendar
  of that month.
* The target is returned on every call, including the first. Prices are not used
  for the signal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SESSIONS_AHEAD = 2
FIRST_DAYS = 3
INVESTED = 1.0
JUNETEENTH_FROM = 2022

MONDAY = 0
THURSDAY = 3
SATURDAY = 5
SUNDAY = 6


def _easter(year: int) -> pd.Timestamp:
    """Easter Sunday by the Gregorian computus."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    offset = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * offset) // 451
    month, day = divmod(h + offset - 7 * m + 114, 31)
    return pd.Timestamp(year, month, day + 1)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year, month, 1)
    shift = (weekday - first.day_of_week) % 7 + 7 * (n - 1)
    return first + pd.Timedelta(days=shift)


def _observed(day: pd.Timestamp) -> pd.Timestamp:
    if day.day_of_week == SATURDAY:
        return day - pd.Timedelta(days=1)
    if day.day_of_week == SUNDAY:
        return day + pd.Timedelta(days=1)
    return day


def _holidays(year: int) -> set[pd.Timestamp]:
    new_year = pd.Timestamp(year, 1, 1)
    if new_year.day_of_week == SUNDAY:
        new_year = new_year + pd.Timedelta(days=1)
    may_end = pd.Timestamp(year, 5, 31)
    days = {
        new_year,  # on a Saturday it is a weekend day anyway: no Friday holiday
        _nth_weekday(year, 1, MONDAY, 3),  # Martin Luther King Jr. Day
        _nth_weekday(year, 2, MONDAY, 3),  # Washington's Birthday
        _easter(year) - pd.Timedelta(days=2),  # Good Friday
        may_end - pd.Timedelta(days=may_end.day_of_week),  # Memorial Day
        _observed(pd.Timestamp(year, 7, 4)),  # Independence Day
        _nth_weekday(year, 9, MONDAY, 1),  # Labor Day
        _nth_weekday(year, 11, THURSDAY, 4),  # Thanksgiving
        _observed(pd.Timestamp(year, 12, 25)),  # Christmas
    }
    if year >= JUNETEENTH_FROM:
        days.add(_observed(pd.Timestamp(year, 6, 19)))
    return days


def _month_sessions(year: int, month: int) -> list[pd.Timestamp]:
    """All scheduled NYSE sessions of a calendar month, in order."""
    first = pd.Timestamp(year, month, 1)
    holidays = _holidays(year)
    days = pd.date_range(first, periods=first.days_in_month, freq="D")
    return [d for d in days if d.day_of_week < SATURDAY and d not in holidays]


def _session_after(date: pd.Timestamp, n: int) -> pd.Timestamp:
    """The n-th scheduled session strictly after ``date``."""
    day = date
    found = 0
    while found < n:
        day = day + pd.Timedelta(days=1)
        if day in _month_sessions(day.year, day.month):
            found += 1
    return day


class Strategy(BaseStrategy):
    universe = ["DIA"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = _session_after(ctx.date.normalize(), SESSIONS_AHEAD)
        sessions = _month_sessions(target.year, target.month)
        in_window = target == sessions[-1] or target in sessions[:FIRST_DAYS]
        return {"DIA": INVESTED if in_window else 0.0}
