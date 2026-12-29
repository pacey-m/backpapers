"""Month-end Treasury rally: hold IEF over the last three trading days.

Paper: Wu, A. (2026), "Can Flow Beat the Date? Date, Dose and the Month-End
Treasury Rally", Zenodo. doi:10.5281/zenodo.25699637

Rules (meta.json "rules"):
1. Trade only IEF, long or flat, with no leverage and no short positions.
2. The holding window is the last three NYSE trading sessions of every calendar
   month, all twelve months alike. IEF is held at 100% of NAV over the three
   close-to-close returns of those sessions: bought at the close of the
   fourth-to-last session and sold at the close of the month's last session.
3. Because an order executes at the next session's close, on each decision date
   d find the second NYSE session after d from the exchange calendar. If that
   session is one of the last three sessions of its month, the target is
   IEF = 1.0; otherwise the target is IEF = 0. This puts the entry decision on
   the fifth-to-last session and the exit decision on the second-to-last session.
4. Outside the window the whole portfolio is in cash. There is no other signal,
   filter, stop or volatility scaling.

Implementation notes
* The NYSE calendar is built from the holiday rules, never from price rows:
  New Year's Day (a Sunday holiday moves to Monday; a Saturday one is not moved),
  MLK Day, Presidents Day, Good Friday, Memorial Day, Juneteenth (from 2022),
  Independence Day, Labor Day, Thanksgiving and Christmas. Juneteenth, July 4
  and Christmas move from Saturday to Friday and from Sunday to Monday.
* The one-off full closures 2018-12-05 and 2025-01-09 are listed explicitly.
  Any later unscheduled closure would have to be added. Half days are sessions.
* "No change" (None) is returned when the position already matches the target,
  so a held position is not rebalanced. The first decision applies the target
  rule directly, even part-way through a window.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "IEF"
WEIGHT = 1.0
WINDOW_SESSIONS = 3
SESSIONS_AHEAD = 2
JUNETEENTH_FIRST_YEAR = 2022
ONE_OFF_CLOSURES = ((2018, 12, 5), (2025, 1, 9))

MONDAY = 0
THURSDAY = 3
SATURDAY = 5
SUNDAY = 6


def nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.day_of_week) % 7 + 7 * (n - 1)
    return first + pd.Timedelta(days=offset)


def observed(year: int, month: int, day: int) -> pd.Timestamp:
    """A fixed-date holiday: Saturday moves to Friday, Sunday to Monday."""
    holiday = pd.Timestamp(year=year, month=month, day=day)
    if holiday.day_of_week == SATURDAY:
        return holiday - pd.Timedelta(days=1)
    if holiday.day_of_week == SUNDAY:
        return holiday + pd.Timedelta(days=1)
    return holiday


def easter_sunday(year: int) -> pd.Timestamp:
    """Gregorian Easter (anonymous algorithm)."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    g = (b - (b + 8) // 25 + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    el = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * el) // 451
    month, day = divmod(h + el - 7 * m + 114, 31)
    return pd.Timestamp(year=year, month=month, day=day + 1)


def holidays(year: int) -> set[pd.Timestamp]:
    new_year = pd.Timestamp(year=year, month=1, day=1)
    if new_year.day_of_week == SUNDAY:
        new_year = new_year + pd.Timedelta(days=1)
    may_end = pd.Timestamp(year=year, month=5, day=31)

    closed = {
        new_year,
        nth_weekday(year, 1, MONDAY, 3),                   # MLK Day
        nth_weekday(year, 2, MONDAY, 3),                   # Presidents Day
        easter_sunday(year) - pd.Timedelta(days=2),        # Good Friday
        may_end - pd.Timedelta(days=may_end.day_of_week),  # Memorial Day
        observed(year, 7, 4),                              # Independence Day
        nth_weekday(year, 9, MONDAY, 1),                   # Labor Day
        nth_weekday(year, 11, THURSDAY, 4),                # Thanksgiving
        observed(year, 12, 25),                            # Christmas
    }
    if year >= JUNETEENTH_FIRST_YEAR:
        closed.add(observed(year, 6, 19))
    closed.update(
        pd.Timestamp(year=y, month=m, day=d) for y, m, d in ONE_OFF_CLOSURES if y == year
    )
    return closed


def next_session(day: pd.Timestamp) -> pd.Timestamp:
    day = day + pd.Timedelta(days=1)
    while day.day_of_week >= SATURDAY or day in holidays(day.year):
        day = day + pd.Timedelta(days=1)
    return day


def in_month_end_window(session: pd.Timestamp) -> bool:
    """True if ``session`` is one of the last three sessions of its month."""
    later = session
    for _ in range(WINDOW_SESSIONS):
        later = next_session(later)
        if later.month != session.month:
            return True
    return False


class Strategy(BaseStrategy):
    universe = ["IEF"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target_session = pd.Timestamp(year=ctx.date.year, month=ctx.date.month, day=ctx.date.day)
        for _ in range(SESSIONS_AHEAD):
            target_session = next_session(target_session)

        want_long = in_month_end_window(target_session)
        is_long = ctx.holdings.get(TICKER, 0.0) > 0.0
        if want_long == is_long:
            return None
        return {TICKER: WEIGHT if want_long else 0.0}
