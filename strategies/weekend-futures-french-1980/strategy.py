"""Weekend effect in Treasury and commodity futures.

Paper: French, K. R. (1980), "Stock returns and the weekend effect",
Journal of Financial Economics 8(1), 55-69. doi:10.1016/0304-405x(80)90021-5
(The paper studies the S&P composite; applying it to futures is an extension.)

Rules (meta.json "rules"):
1. The strategy is evaluated at every NYSE session close. Orders decided at one
   session's close are executed at the next session's close.
2. The NYSE calendar of scheduled holidays is computed from fixed rules: New
   Year's Day (moved to Monday if it falls on Sunday, not observed if it falls
   on Saturday), Martin Luther King Day (third Monday of January), Washington's
   Birthday (third Monday of February), Good Friday, Memorial Day (last Monday
   of May), Juneteenth (from 2022), Independence Day, Labor Day (first Monday of
   September), Thanksgiving (fourth Thursday of November) and Christmas.
   Juneteenth, Independence Day and Christmas move to Friday if on Saturday and
   to Monday if on Sunday. The next scheduled session is the next weekday that
   is not one of these holidays.
3. A session is the last of its week if the next scheduled session falls in a
   different Monday-to-Sunday calendar week.
4. Entry: on a decision date that is not the last session of its week, but whose
   next scheduled session is the last of that week (normally Thursday), set the
   target weight of each of the seven futures to -1/7 (gross exposure 100%, all
   short). The trade fills at the close of the week's last session.
5. Exit: on a decision date that is the last session of its week (normally
   Friday), set all target weights to zero. The trade fills at the close of the
   first session of the following week, so the short is held for exactly that
   close-to-close weekend interval, including any holiday in between.
6. On all other decision dates the target weights are zero. The portfolio is
   therefore flat about 80% of sessions.

Implementation notes
* Week ends come from the rule-based holiday calendar, never from later rows of
  the price data. Weeks are compared by ISO (year, week), which runs Monday to
  Sunday. Easter uses the anonymous Gregorian algorithm; Good Friday is two days
  before Easter Sunday.
* Unscheduled closures are not anticipated.
* Zero weights are returned explicitly on every non-entry date.
* A future with no price on the decision date gets zero weight; its 1/7 is not
  redistributed.
* No price history is needed, so lookback is 1.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FUTURES = ["ZN=F", "ZB=F", "CL=F", "GC=F", "HG=F", "ZC=F", "ZS=F"]
SHORT_WEIGHT = -1.0 / 7.0
JUNETEENTH_FIRST_YEAR = 2022

MONDAY = 0
THURSDAY = 3
FRIDAY = 4
SATURDAY = 5
SUNDAY = 6


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def _last_monday_of_may(year: int) -> pd.Timestamp:
    end = pd.Timestamp(year=year, month=5, day=31)
    return end - pd.Timedelta(days=(end.day_of_week - MONDAY) % 7)


def _easter_sunday(year: int) -> pd.Timestamp:
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    shift = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * shift) // 451
    month, day = divmod(h + shift - 7 * m + 114, 31)
    return pd.Timestamp(year=year, month=month, day=day + 1)


def _observed(holiday: pd.Timestamp) -> pd.Timestamp:
    """Saturday moves to Friday, Sunday moves to Monday."""
    if holiday.day_of_week == SATURDAY:
        return holiday - pd.Timedelta(days=1)
    if holiday.day_of_week == SUNDAY:
        return holiday + pd.Timedelta(days=1)
    return holiday


def _holidays(year: int) -> set[pd.Timestamp]:
    holidays = {
        _nth_weekday(year, 1, MONDAY, 3),
        _nth_weekday(year, 2, MONDAY, 3),
        _easter_sunday(year) - pd.Timedelta(days=2),
        _last_monday_of_may(year),
        _observed(pd.Timestamp(year=year, month=7, day=4)),
        _nth_weekday(year, 9, MONDAY, 1),
        _nth_weekday(year, 11, THURSDAY, 4),
        _observed(pd.Timestamp(year=year, month=12, day=25)),
    }
    new_year = pd.Timestamp(year=year, month=1, day=1)
    if new_year.day_of_week != SATURDAY:
        holidays.add(_observed(new_year))
    if year >= JUNETEENTH_FIRST_YEAR:
        holidays.add(_observed(pd.Timestamp(year=year, month=6, day=19)))
    return holidays


def _next_session(date: pd.Timestamp) -> pd.Timestamp:
    day = date + pd.Timedelta(days=1)
    while day.day_of_week > FRIDAY or day in _holidays(day.year):
        day = day + pd.Timedelta(days=1)
    return day


def _is_last_of_week(date: pd.Timestamp) -> bool:
    this_week = tuple(date.isocalendar())[:2]
    next_week = tuple(_next_session(date).isocalendar())[:2]
    return this_week != next_week


class Strategy(BaseStrategy):
    universe = ["ZN=F", "ZB=F", "CL=F", "GC=F", "HG=F", "ZC=F", "ZS=F"]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {ticker: 0.0 for ticker in FUTURES}
        date = ctx.date.normalize()

        # Exit: the last session of the week always targets a flat book.
        if _is_last_of_week(date):
            return flat

        # Entry: only when the next scheduled session ends this week.
        if not _is_last_of_week(_next_session(date)):
            return flat

        latest = prices.iloc[-1]
        return {
            ticker: SHORT_WEIGHT if ticker in latest.index and pd.notna(latest[ticker]) else 0.0
            for ticker in FUTURES
        }
