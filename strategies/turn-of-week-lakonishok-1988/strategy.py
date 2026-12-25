"""Turn-of-week effect: short the Dow over the Monday return.

Paper: Lakonishok, J. and Smidt, S. (1988), "Are Seasonal Anomalies Real? A
Ninety-Year Perspective", Review of Financial Studies 1(4), 403-425.
doi:10.1093/rfs/1.4.403

Rules (meta.json "rules"):
1. The strategy trades only DIA and is evaluated every NYSE session. The target
   weight is either -100% of NAV (short DIA) or 0% (cash).
2. Trades execute at the close of the session after the decision, so on each
   decision date t first find n, the next scheduled NYSE session after t, using
   the exchange calendar, which is known in advance.
3. n is the last session of its week if the scheduled session after n falls in a
   different calendar week (Monday to Sunday).
4. If n is the last session of its week, set the target weight of DIA to -1.0.
   The short is then opened at the close of n, normally a Friday, or a Thursday
   when Friday is a holiday.
5. Otherwise set the target weight to 0. In particular, the decision made on the
   last session of a week covers the short at the close of the first session of
   the next week (Tuesday when Monday is a holiday).
6. The position therefore earns exactly one close-to-close return per week: from
   the last close of one week to the close of the first session of the next. It
   is in cash about 80% of sessions.

Implementation notes
* A target is returned on every session, as the rules state.
* The NYSE calendar is built in code because the next rows of ``prices`` are not
  available at the decision date. It covers the regular holidays (New Year's Day
  is not observed when it falls on a Saturday; Juneteenth from 2022) and the
  one-off closures of 2018-12-05 and 2025-01-09, which are treated as part of
  the schedule.
* Weeks are compared by the date of their Monday, so year boundaries need no
  special handling.
* The signal depends only on the calendar, so ``prices`` is not used.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT_WEIGHT = -1.0
JUNETEENTH_FIRST_YEAR = 2022
ONE_OFF_CLOSURES = (pd.Timestamp("2018-12-05"), pd.Timestamp("2025-01-09"))

MONDAY = 0
THURSDAY = 3
SATURDAY = 5
SUNDAY = 6


def nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    """The n-th given weekday (Monday = 0) of a month."""
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def observed(day: pd.Timestamp) -> pd.Timestamp:
    """Saturday holidays move to Friday, Sunday holidays to Monday."""
    if day.day_of_week == SATURDAY:
        return day - pd.Timedelta(days=1)
    if day.day_of_week == SUNDAY:
        return day + pd.Timedelta(days=1)
    return day


def easter_sunday(year: int) -> pd.Timestamp:
    """Gregorian computus."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    el = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * el) // 451
    month, day = divmod(h + el - 7 * m + 114, 31)
    return pd.Timestamp(year=year, month=month, day=day + 1)


def holidays(year: int) -> list[pd.Timestamp]:
    """Regular NYSE full-day holidays of a year."""
    new_year = pd.Timestamp(year=year, month=1, day=1)
    if new_year.day_of_week == SUNDAY:
        new_year = new_year + pd.Timedelta(days=1)
    may_end = pd.Timestamp(year=year, month=5, day=31)

    days = [
        new_year,
        nth_weekday(year, 1, MONDAY, 3),                      # MLK Day
        nth_weekday(year, 2, MONDAY, 3),                      # Washington's Birthday
        easter_sunday(year) - pd.Timedelta(days=2),           # Good Friday
        may_end - pd.Timedelta(days=may_end.day_of_week),     # Memorial Day
        observed(pd.Timestamp(year=year, month=7, day=4)),    # Independence Day
        nth_weekday(year, 9, MONDAY, 1),                      # Labor Day
        nth_weekday(year, 11, THURSDAY, 4),                   # Thanksgiving
        observed(pd.Timestamp(year=year, month=12, day=25)),  # Christmas
    ]
    if year >= JUNETEENTH_FIRST_YEAR:
        days.append(observed(pd.Timestamp(year=year, month=6, day=19)))
    return days


def is_session(day: pd.Timestamp) -> bool:
    if day.day_of_week >= SATURDAY:
        return False
    return day not in ONE_OFF_CLOSURES and day not in holidays(day.year)


def next_session(day: pd.Timestamp) -> pd.Timestamp:
    """The first scheduled NYSE session after ``day``."""
    candidate = day + pd.Timedelta(days=1)
    while not is_session(candidate):
        candidate = candidate + pd.Timedelta(days=1)
    return candidate


def week_monday(day: pd.Timestamp) -> pd.Timestamp:
    return day - pd.Timedelta(days=day.day_of_week)


class Strategy(BaseStrategy):
    universe = ["DIA"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        n = next_session(ctx.date.normalize())
        n_is_last_of_week = week_monday(next_session(n)) != week_monday(n)
        return {"DIA": SHORT_WEIGHT if n_is_last_of_week else 0.0}
