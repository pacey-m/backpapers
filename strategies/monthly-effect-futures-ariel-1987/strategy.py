"""Monthly effect in bond and commodity futures.

Paper: Ariel, R. A. (1987), "A monthly effect in stock returns", Journal of
Financial Economics 18(1), 161-174. doi:10.1016/0304-405x(87)90066-3
(Applying the calendar window to futures is an extension, not a result of the
paper.)

Rules (meta.json "rules"):
1. Universe: ZN=F, ZB=F, GC=F, SI=F, HG=F, CL=F, ZC=F and ZS=F, evaluated on
   every NYSE session (daily).
2. The holding window of each month is the set of daily close-to-close returns of
   the last NYSE session of the previous month and of the first eight NYSE
   sessions of the month (nine returns in all).
3. Orders fill at the next session's close. So on decision date t, find the
   second NYSE session after t (call it s). The target is 'invested' if s is the
   last session of its calendar month or one of the first eight sessions of its
   calendar month, and 'flat' otherwise.
4. Find future sessions from the calendar only, never from future prices. A
   session is a weekday that is not a scheduled NYSE holiday: New Year's Day
   (Monday if it falls on a Sunday; not observed if it falls on a Saturday),
   Martin Luther King Jr. Day (third Monday of January), Washington's Birthday
   (third Monday of February), Good Friday, Memorial Day (last Monday of May),
   Juneteenth (from 2022), Independence Day, Labor Day (first Monday of
   September), Thanksgiving (fourth Thursday of November) and Christmas.
   Juneteenth, Independence Day and Christmas move to Friday if on a Saturday
   and to Monday if on a Sunday.
5. When the target turns from flat to invested, set each of the eight futures to
   a notional weight of +12.5% of NAV (100% gross exposure, long only).
6. While the target stays invested, make no change.
7. When the target is flat, set all weights to zero.
8. In effect, the position is opened at the close of the second-to-last session
   of the month and closed at the close of the eighth session of the next month.
   It is out of the market for more than half of the time (roughly 55-60% of
   sessions).

Implementation notes
* Sessions, and a session's position within its month, come from the calendar
  built here by rule, not from the price history. Unscheduled closures are not
  anticipated.
* "Target stays invested" is read from ctx.holdings: if anything is held, no
  change. If the target is invested and nothing is held (including a first
  decision that falls mid-window), the positions are opened.
* A market with no price anywhere in the window gets weight 0, and its share is
  not redistributed. A market that only lacks a price on t keeps its 12.5%.
* Price levels are never used.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.125
FIRST_SESSIONS = 8
SESSIONS_AHEAD = 2
JUNETEENTH_FROM = 2022
MONDAY = 0
THURSDAY = 3
SATURDAY = 5
SUNDAY = 6


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def _nearest_weekday(day: pd.Timestamp) -> pd.Timestamp:
    """Saturday holidays move to Friday, Sunday holidays to Monday."""
    if day.day_of_week == SATURDAY:
        return day - pd.Timedelta(days=1)
    if day.day_of_week == SUNDAY:
        return day + pd.Timedelta(days=1)
    return day


def _easter_sunday(year: int) -> pd.Timestamp:
    """Gregorian computus."""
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


def _holidays(year: int) -> set[pd.Timestamp]:
    """Scheduled NYSE holidays of one calendar year."""
    memorial_end = pd.Timestamp(year=year, month=5, day=31)
    days = {
        _nth_weekday(year, 1, MONDAY, 3),
        _nth_weekday(year, 2, MONDAY, 3),
        _easter_sunday(year) - pd.Timedelta(days=2),
        memorial_end - pd.Timedelta(days=memorial_end.day_of_week),
        _nearest_weekday(pd.Timestamp(year=year, month=7, day=4)),
        _nth_weekday(year, 9, MONDAY, 1),
        _nth_weekday(year, 11, THURSDAY, 4),
        _nearest_weekday(pd.Timestamp(year=year, month=12, day=25)),
    }
    new_year = pd.Timestamp(year=year, month=1, day=1)
    if new_year.day_of_week != SATURDAY:
        days.add(_nearest_weekday(new_year))
    if year >= JUNETEENTH_FROM:
        days.add(_nearest_weekday(pd.Timestamp(year=year, month=6, day=19)))
    return days


def _is_session(day: pd.Timestamp) -> bool:
    return day.day_of_week < SATURDAY and day not in _holidays(day.year)


def _next_session(day: pd.Timestamp) -> pd.Timestamp:
    following = day + pd.Timedelta(days=1)
    while not _is_session(following):
        following += pd.Timedelta(days=1)
    return following


def _in_window(session: pd.Timestamp) -> bool:
    """True if the session is the last, or one of the first eight, of its month."""
    if _next_session(session).month != session.month:
        return True
    earlier = sum(
        _is_session(pd.Timestamp(year=session.year, month=session.month, day=d))
        for d in range(1, session.day)
    )
    return earlier < FIRST_SESSIONS


class Strategy(BaseStrategy):
    universe = ["ZN=F", "ZB=F", "GC=F", "SI=F", "HG=F", "CL=F", "ZC=F", "ZS=F"]
    rebalance = "D"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        s = pd.Timestamp(year=ctx.date.year, month=ctx.date.month, day=ctx.date.day)
        for _ in range(SESSIONS_AHEAD):
            s = _next_session(s)

        if not _in_window(s):
            return {t: 0.0 for t in self.universe}
        if ctx.holdings:
            return None
        return {
            t: (SLICE if t in prices.columns and bool(prices[t].notna().any()) else 0.0)
            for t in self.universe
        }
