"""Turn-of-the-month effect in US stocks.

Paper: Ogden, J. P. (1990), "Turn-of-Month Evaluations of Liquid Profits and
Stock Returns: A Common Explanation for the Monthly and January Effects",
The Journal of Finance. doi:10.2307/2328723

Rules (meta.json "rules"):
1. Every NYSE session t, using only the calendar, find n, the position of t
   among the sessions of its calendar month (1 = first session), and R, the
   number of NYSE sessions still to come in that month after t.
2. R is computed from the known NYSE holiday schedule, not from future prices:
   count the Monday-to-Friday dates after t in the same month, excluding New
   Year's Day, Martin Luther King Day (third Monday of January), Presidents' Day
   (third Monday of February), Good Friday, Memorial Day (last Monday of May),
   Juneteenth (June 19, from 2022), Independence Day, Labor Day (first Monday of
   September), Thanksgiving (fourth Thursday of November) and Christmas.
3. Fixed-date holidays that fall on a Sunday are observed the following Monday,
   and those on a Saturday the preceding Friday, except that a Saturday New
   Year's Day does not close the exchange on December 31.
4. If R <= 2 or n = 1, set the SPY target weight to 1.0. Otherwise set it to 0.
5. Because orders fill at the next session's close, this holds SPY from the
   close of the second-to-last session of a month to the close of the third
   session of the next month. It earns the returns of the last session of the
   month and the first three sessions of the new one.
6. The same window and the same 100% weight apply to every month, including the
   turn from December to January.
7. Outside the window the portfolio is entirely in cash. The strategy is
   expected to be out of the market about 80% of the time.

Implementation notes
* n is the number of rows of the price index that fall in t's calendar month.
  The window ends at t and lookback = 30 sessions always covers the whole month.
* R comes only from the holiday rules above, never from later index rows or
  ctx.sessions_left_in_month. Unscheduled exchange closures are therefore not
  anticipated.
* Good Friday is two days before Easter Sunday (anonymous Gregorian algorithm).
* The target weight (1.0 or 0.0) is returned on every call.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

DAYS_BEFORE_MONTH_END = 2   # in the market when R <= this
FIRST_SESSIONS = 1          # or when n <= this
JUNETEENTH_FROM = 2022
MONDAY = 0
THURSDAY = 3
SATURDAY = 5
SUNDAY = 6


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.day_of_week) % 7 + 7 * (n - 1)
    return first + pd.Timedelta(days=offset)


def _observed(day: pd.Timestamp) -> pd.Timestamp:
    if day.day_of_week == SUNDAY:
        return day + pd.Timedelta(days=1)
    if day.day_of_week == SATURDAY:
        return day - pd.Timedelta(days=1)
    return day


def _easter_sunday(year: int) -> pd.Timestamp:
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


def _nyse_holidays(year: int) -> set[pd.Timestamp]:
    may_end = pd.Timestamp(year=year, month=5, day=31)
    holidays = {
        _nth_weekday(year, 1, MONDAY, 3),                       # Martin Luther King Day
        _nth_weekday(year, 2, MONDAY, 3),                       # Presidents' Day
        _easter_sunday(year) - pd.Timedelta(days=2),            # Good Friday
        may_end - pd.Timedelta(days=may_end.day_of_week),       # Memorial Day
        _observed(pd.Timestamp(year=year, month=7, day=4)),     # Independence Day
        _nth_weekday(year, 9, MONDAY, 1),                       # Labor Day
        _nth_weekday(year, 11, THURSDAY, 4),                    # Thanksgiving
        _observed(pd.Timestamp(year=year, month=12, day=25)),   # Christmas
    }
    new_year = pd.Timestamp(year=year, month=1, day=1)
    if new_year.day_of_week != SATURDAY:
        holidays.add(_observed(new_year))
    if year >= JUNETEENTH_FROM:
        holidays.add(_observed(pd.Timestamp(year=year, month=6, day=19)))
    return holidays


def _sessions_left_in_month(t: pd.Timestamp) -> int:
    holidays = _nyse_holidays(t.year)
    later = [
        pd.Timestamp(year=t.year, month=t.month, day=d)
        for d in range(t.day + 1, t.days_in_month + 1)
    ]
    return sum(1 for d in later if d.day_of_week < SATURDAY and d not in holidays)


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "D"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        t = ctx.date
        n = int(((prices.index.year == t.year) & (prices.index.month == t.month)).sum())
        remaining = _sessions_left_in_month(t)
        in_window = remaining <= DAYS_BEFORE_MONTH_END or n <= FIRST_SESSIONS
        return {"SPY": 1.0 if in_window else 0.0}
