"""Weekend effect: short US stocks from Friday's close to Monday's close.

Paper: French, K. R. (1980), "Stock returns and the weekend effect",
Journal of Financial Economics 8(1), 55-69. doi:10.1016/0304-405x(80)90021-5

Rules (meta.json "rules"):
1. Trade SPY only. The strategy is evaluated daily, and a weight decided on one
   session is traded at the close of the next session.
2. Build the NYSE calendar of future sessions from fixed rules, without using
   future prices. Sessions are weekdays other than these holidays: New Year's Day
   (moved to Monday if it falls on Sunday, not observed if it falls on Saturday);
   Martin Luther King Jr. Day (third Monday of January); Washington's Birthday
   (third Monday of February); Good Friday; Memorial Day (last Monday of May);
   Juneteenth (from 2022); Independence Day (4 July); Labor Day (first Monday of
   September); Thanksgiving (fourth Thursday of November); Christmas Day.
   Juneteenth, Independence Day and Christmas move to Friday if they fall on
   Saturday and to Monday if they fall on Sunday.
3. On each decision date t, let s be the next session after t and u the next
   session after s, both taken from that calendar.
4. If u falls in a later calendar week (Monday to Sunday) than s, then s is the
   last session of its week: set the SPY weight to -1.0, so the short is opened
   at the close of s.
5. Otherwise set the SPY weight to 0, so any open short is covered at the close
   of the next session, which is the first session of the new week.
6. The result is a short position of 100% of NAV from the close of each week's
   last session (usually Friday) to the close of the following week's first
   session (usually Monday), including long holiday weekends. The strategy is in
   cash about 80% of the time.

Implementation notes
* Future sessions come only from the holiday rules above, never from the price
  index, which ends at t. Unscheduled closures are not anticipated.
* Early-close days count as ordinary sessions.
* Calendar weeks are compared as (ISO year, ISO week), which run Monday to
  Sunday and order correctly across year boundaries.
* Good Friday is Easter Sunday minus 2 days (anonymous Gregorian computus).
* An explicit target (-1.0 or 0.0) is returned on every decision date. No price
  history is needed, so lookback is 1.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT_WEIGHT = -1.0
JUNETEENTH_FIRST_YEAR = 2022
MONDAY = 0
THURSDAY = 3
SATURDAY = 5
SUNDAY = 6


def easter_sunday(year: int) -> pd.Timestamp:
    a = year % 19
    b, c = year // 100, year % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    j = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * j) // 451
    month, day = divmod(h + j - 7 * m + 114, 31)
    return pd.Timestamp(year=year, month=month, day=day + 1)


def nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.day_of_week) % 7 + 7 * (n - 1)
    return first + pd.Timedelta(days=offset)


def nearest_weekday(day: pd.Timestamp) -> pd.Timestamp:
    """Saturday holidays move to Friday, Sunday holidays to Monday."""
    if day.day_of_week == SATURDAY:
        return day - pd.Timedelta(days=1)
    if day.day_of_week == SUNDAY:
        return day + pd.Timedelta(days=1)
    return day


def nyse_holidays(year: int) -> set[pd.Timestamp]:
    new_year = pd.Timestamp(year=year, month=1, day=1)
    may_end = pd.Timestamp(year=year, month=5, day=31)
    holidays = {
        nth_weekday(year, 1, MONDAY, 3),                  # Martin Luther King Jr. Day
        nth_weekday(year, 2, MONDAY, 3),                  # Washington's Birthday
        easter_sunday(year) - pd.Timedelta(days=2),       # Good Friday
        may_end - pd.Timedelta(days=may_end.day_of_week),  # Memorial Day
        nearest_weekday(pd.Timestamp(year=year, month=7, day=4)),
        nth_weekday(year, 9, MONDAY, 1),                  # Labor Day
        nth_weekday(year, 11, THURSDAY, 4),               # Thanksgiving
        nearest_weekday(pd.Timestamp(year=year, month=12, day=25)),
    }
    # A Saturday New Year's Day is not observed (no holiday on 31 December).
    if new_year.day_of_week != SATURDAY:
        holidays.add(nearest_weekday(new_year))
    if year >= JUNETEENTH_FIRST_YEAR:
        holidays.add(nearest_weekday(pd.Timestamp(year=year, month=6, day=19)))
    return holidays


def next_session(day: pd.Timestamp) -> pd.Timestamp:
    candidate = day + pd.Timedelta(days=1)
    while candidate.day_of_week >= SATURDAY or candidate in nyse_holidays(candidate.year):
        candidate = candidate + pd.Timedelta(days=1)
    return candidate


def iso_week(day: pd.Timestamp) -> tuple[int, int]:
    year, week, _ = day.isocalendar()
    return int(year), int(week)


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        s = next_session(ctx.date.normalize())
        u = next_session(s)
        is_last_of_week = iso_week(u) > iso_week(s)
        return {"SPY": SHORT_WEIGHT if is_last_of_week else 0.0}
