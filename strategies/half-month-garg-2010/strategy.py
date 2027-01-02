"""Half-month effect in the S&P 500 (Garg, Bodla and Chhabra).

Paper: Garg, A. K., Bodla, B. S. and Chhabra, S. (2010), "Seasonal Anomalies in
Stock Returns: A Study of Developed and Emerging Markets", IIMS Journal of
Management Science 1(2), 165-179. doi:10.1177/ims.2010.1.2.165

Rules (meta.json "rules"):
1. Trade only SPY, standing in for the S&P 500 index. Decide every NYSE session
   (D), with orders filled at the next session's close. The position is either
   100% of NAV long (our choice) or all cash; there are no shorts and no
   leverage.
2. A session's close-to-close return belongs to the first half-month if the
   session's calendar date is the 30th or 31st, or from the 1st to the 14th.
   Sessions dated the 15th to the 29th belong to the second half. A session
   dated the 30th or 31st counts toward the following month's first half. Only
   the session's own date matters, with no adjustment for weekends or holidays.
3. Buy in the second half and sell after the first half: on each decision date
   t, take the calendar date of the second NYSE session after t, and set the SPY
   target to 1.0 if that date is in the first half-month. SPY is then bought at
   the close of the last second-half session before the window and sold at the
   close of the last first-half session (our choice of order timing). The
   session calendar is known in advance from the exchange's holiday schedule.
4. On every other decision date set the SPY target to 0 and stay in cash through
   the second half (our choice: no short). The strategy is expected to be out of
   the market about half the time.

Implementation notes
* A decision on t fills at the close of t+1, so the weight earns the return of
  session t+2. That is the session whose date is tested; no extra lag is added.
* The second session after t comes from the published NYSE holiday rules, not
  from price rows: weekdays minus the regular holidays (with their weekend
  observance rules) and the one-off closures of 2018-12-05 and 2025-01-09.
* February has no 30th, so its following window starts on 1 March.
* The target is returned on every call. Prices are not used, so lookback is 1.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FIRST_HALF_LAST_DAY = 14
NEXT_WINDOW_FIRST_DAY = 30
SESSIONS_AHEAD = 2
JUNETEENTH_FROM = 2022
ONE_OFF_CLOSURES = ("2018-12-05", "2025-01-09")

MONDAY = 0
THURSDAY = 3
FRIDAY = 4
SATURDAY = 5
SUNDAY = 6


def nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def observed(year: int, month: int, day: int) -> pd.Timestamp:
    """A fixed-date holiday: Saturday moves to Friday, Sunday to Monday."""
    date = pd.Timestamp(year=year, month=month, day=day)
    if date.day_of_week == SATURDAY:
        return date - pd.Timedelta(days=1)
    if date.day_of_week == SUNDAY:
        return date + pd.Timedelta(days=1)
    return date


def easter_sunday(year: int) -> pd.Timestamp:
    """Gregorian Easter (anonymous algorithm)."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    j = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * j) // 451
    month, day = divmod(h + j - 7 * m + 114, 31)
    return pd.Timestamp(year=year, month=month, day=day + 1)


def nyse_holidays(year: int) -> set[pd.Timestamp]:
    may_end = pd.Timestamp(year=year, month=5, day=31)
    holidays = {
        nth_weekday(year, 1, MONDAY, 3),
        nth_weekday(year, 2, MONDAY, 3),
        easter_sunday(year) - pd.Timedelta(days=SUNDAY - FRIDAY),
        may_end - pd.Timedelta(days=(may_end.day_of_week - MONDAY) % 7),
        observed(year, 7, 4),
        nth_weekday(year, 9, MONDAY, 1),
        nth_weekday(year, 11, THURSDAY, 4),
        observed(year, 12, 25),
    }
    # New Year's Day on a Saturday is not observed on the Friday before.
    new_year = pd.Timestamp(year=year, month=1, day=1)
    if new_year.day_of_week != SATURDAY:
        holidays.add(observed(year, 1, 1))
    if year >= JUNETEENTH_FROM:
        holidays.add(observed(year, 6, 19))
    holidays.update(pd.Timestamp(d) for d in ONE_OFF_CLOSURES)
    return holidays


def session_after(date: pd.Timestamp, count: int) -> pd.Timestamp:
    """The ``count``-th NYSE session strictly after ``date``."""
    day = date.normalize()
    found = 0
    while found < count:
        day = day + pd.Timedelta(days=1)
        if day.day_of_week < SATURDAY and day not in nyse_holidays(day.year):
            found += 1
    return day


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        day = session_after(ctx.date, SESSIONS_AHEAD).day
        first_half = day <= FIRST_HALF_LAST_DAY or day >= NEXT_WINDOW_FIRST_DAY
        return {"SPY": 1.0 if first_half else 0.0}
