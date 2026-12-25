"""Pre-holiday effect on the Dow.

Paper: Lakonishok, J. and Smidt, S. (1988), "Are Seasonal Anomalies Real? A
Ninety-Year Perspective", Review of Financial Studies 1(4), 403-425.
doi:10.1093/rfs/1.4.403

Rules (meta.json "rules"):
1. Instrument: DIA. The only possible weights are 100% of NAV in DIA or 0% (all
   cash).
2. Build the scheduled NYSE holiday calendar by rule for every year needed,
   including the year after the decision date. New Year's Day is 1 January; if
   it falls on a Sunday the holiday is Monday 2 January, and if it falls on a
   Saturday there is no holiday for it (31 December stays an ordinary session).
3. Other holidays: Martin Luther King Jr. Day (third Monday of January);
   Washington's Birthday (third Monday of February); Good Friday (two days
   before Gregorian Easter Sunday); Memorial Day (last Monday of May);
   Juneteenth (19 June, only from 2022); Independence Day (4 July); Labor Day
   (first Monday of September); Thanksgiving (fourth Thursday of November);
   Christmas (25 December).
4. For Juneteenth, Independence Day and Christmas, a date falling on Saturday is
   observed on the preceding Friday, and a date falling on Sunday on the
   following Monday.
5. A scheduled session is any Monday to Friday that is not one of these
   holidays. Early-close days count as ordinary sessions. Unscheduled closures
   (for example national days of mourning or weather) are not holidays in this
   calendar.
6. A pre-holiday session is the last scheduled session before a holiday.
7. Decide at every daily close. Let t be the decision date, s1 the first
   scheduled session after t and s2 the second. Because trades execute at the
   close of s1 and the position then earns the return from the close of s1 to
   the close of s2, set the DIA weight to 100% if s2 is a pre-holiday session and
   to 0% otherwise.
8. The result is that DIA is bought at the close of the session before the
   pre-holiday session and sold at the close of the pre-holiday session. The
   strategy is expected to be in cash on about 96% of sessions, with about nine
   or ten one-day holdings a year. Cash earns nothing.

Implementation notes
* The calendar is computed from dates alone, never from the price index, because
  s1 and s2 lie in the future.
* s2 is a pre-holiday session when a holiday falls strictly between s2 and s3,
  the scheduled session after s2.
* Holidays are generated for the decision date's year and the following year.
* Easter uses the anonymous Gregorian (Meeus/Jones/Butcher) algorithm.
* The target weight is returned on every decision date. No price history is
  needed, so lookback is 1.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "DIA"
JUNETEENTH_FIRST_YEAR = 2022
MONDAY = 0
THURSDAY = 3
SATURDAY = 5
SUNDAY = 6
ONE_DAY = pd.Timedelta(days=1)


def _date(year: int, month: int, day: int) -> pd.Timestamp:
    return pd.Timestamp(year=year, month=month, day=day)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = _date(year, month, 1)
    offset = (weekday - first.day_of_week) % 7 + 7 * (n - 1)
    return first + pd.Timedelta(days=offset)


def _easter_sunday(year: int) -> pd.Timestamp:
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    ell = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * ell) // 451
    month, day = divmod(h + ell - 7 * m + 114, 31)
    return _date(year, month, day + 1)


def _observed(holiday: pd.Timestamp) -> pd.Timestamp:
    """Saturday moves to the preceding Friday, Sunday to the following Monday."""
    if holiday.day_of_week == SATURDAY:
        return holiday - ONE_DAY
    if holiday.day_of_week == SUNDAY:
        return holiday + ONE_DAY
    return holiday


def _holidays(year: int) -> set[pd.Timestamp]:
    may_end = _date(year, 5, 31)
    days = {
        _nth_weekday(year, 1, MONDAY, 3),                              # Martin Luther King Jr. Day
        _nth_weekday(year, 2, MONDAY, 3),                              # Washington's Birthday
        _easter_sunday(year) - pd.Timedelta(days=2),                   # Good Friday
        may_end - pd.Timedelta(days=(may_end.day_of_week - MONDAY) % 7),  # Memorial Day
        _observed(_date(year, 7, 4)),                                  # Independence Day
        _nth_weekday(year, 9, MONDAY, 1),                              # Labor Day
        _nth_weekday(year, 11, THURSDAY, 4),                           # Thanksgiving
        _observed(_date(year, 12, 25)),                                # Christmas
    }
    if year >= JUNETEENTH_FIRST_YEAR:
        days.add(_observed(_date(year, 6, 19)))
    new_year = _date(year, 1, 1)
    if new_year.day_of_week != SATURDAY:
        days.add(_observed(new_year))
    return days


def _next_session(day: pd.Timestamp, holidays: set[pd.Timestamp]) -> pd.Timestamp:
    day = day + ONE_DAY
    while day.day_of_week >= SATURDAY or day in holidays:
        day = day + ONE_DAY
    return day


def _holiday_between(start: pd.Timestamp, end: pd.Timestamp, holidays: set[pd.Timestamp]) -> bool:
    return any(start < holiday < end for holiday in holidays)


class Strategy(BaseStrategy):
    universe = ["DIA"]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        t = _date(ctx.date.year, ctx.date.month, ctx.date.day)
        holidays = _holidays(t.year) | _holidays(t.year + 1)
        s1 = _next_session(t, holidays)
        s2 = _next_session(s1, holidays)
        s3 = _next_session(s2, holidays)
        return {TICKER: 1.0 if _holiday_between(s2, s3, holidays) else 0.0}
