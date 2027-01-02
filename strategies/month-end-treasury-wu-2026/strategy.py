"""Month-end Treasury rally: long IEF over the last three trading days of the month.

Paper: Wu, A. (2026), "Can Flow Beat the Date? Date, Dose and the Month-End
Treasury Rally", Zenodo. doi:10.5281/zenodo.25699637

Rules (meta.json "rules"):
1. Trade one instrument, IEF. Each calendar month, the holding window is the last
   three NYSE trading sessions of the month (call them L-2, L-1 and L, where L is
   the final session).
2. Be long IEF from the close of the session just before L-2 to the close of L,
   so that the position earns exactly the daily returns of L-2, L-1 and L. The
   position is 100% of NAV with no leverage (our choice of size).
3. Decide every session. Orders fill at the next session's close, so on decision
   date D set the target to 100% IEF if the second NYSE session after D is one of
   the last three sessions of its month, and to 0% otherwise. Work out the
   sessions from the NYSE holiday calendar, which is known in advance, not from
   future price data.
4. On all other days hold cash, so the strategy is out of the market about six
   days in seven. There is no flow signal, trend filter, stop or volatility
   scaling.

Implementation notes
* NYSE sessions are weekdays minus the scheduled holidays: New Year's Day (the
  Monday after if it falls on a Sunday; no closure on 31 December if it falls on
  a Saturday), Martin Luther King Day, Presidents' Day, Good Friday, Memorial
  Day, Juneteenth (from 2022), Independence Day, Labor Day, Thanksgiving and
  Christmas. Juneteenth, Independence Day and Christmas move to Friday when they
  fall on a Saturday and to Monday when they fall on a Sunday.
* Unscheduled closures are not known in advance and are not included. Those of
  2018-12-05 and 2025-01-09 are not near a month-end.
* The target is returned on every session, as rule 3 states. No price history
  is used, so lookback is 1.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "IEF"
WINDOW_SESSIONS = 3      # the last three sessions of each month
SESSIONS_AHEAD = 2       # a decision on D governs the return of the second session after D
POSITION = 1.0
JUNETEENTH_FROM = 2022


def _day(year: int, month: int, day: int) -> pd.Timestamp:
    return pd.Timestamp(year=year, month=month, day=day)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    """The n-th given weekday (Monday = 0) of a month."""
    first = _day(year, month, 1)
    offset = (weekday - first.day_of_week) % 7 + 7 * (n - 1)
    return first + pd.Timedelta(days=offset)


def _observed(holiday: pd.Timestamp) -> pd.Timestamp:
    """Saturday holidays are observed on Friday, Sunday holidays on Monday."""
    if holiday.day_of_week == 5:
        return holiday - pd.Timedelta(days=1)
    if holiday.day_of_week == 6:
        return holiday + pd.Timedelta(days=1)
    return holiday


def _easter(year: int) -> pd.Timestamp:
    """Easter Sunday in the Gregorian calendar."""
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
    return _day(year, month, day + 1)


def _holidays(year: int) -> set[pd.Timestamp]:
    new_year = _day(year, 1, 1)
    if new_year.day_of_week == 6:
        new_year = _day(year, 1, 2)
    may_end = _day(year, 5, 31)
    holidays = {
        new_year,
        _nth_weekday(year, 1, 0, 3),                           # Martin Luther King Day
        _nth_weekday(year, 2, 0, 3),                           # Presidents' Day
        _easter(year) - pd.Timedelta(days=2),                  # Good Friday
        may_end - pd.Timedelta(days=may_end.day_of_week),      # Memorial Day
        _observed(_day(year, 7, 4)),                           # Independence Day
        _nth_weekday(year, 9, 0, 1),                           # Labor Day
        _nth_weekday(year, 11, 3, 4),                          # Thanksgiving
        _observed(_day(year, 12, 25)),                         # Christmas
    }
    if year >= JUNETEENTH_FROM:
        holidays.add(_observed(_day(year, 6, 19)))
    return holidays


def _next_session(date: pd.Timestamp) -> pd.Timestamp:
    following = date + pd.Timedelta(days=1)
    while following.day_of_week >= 5 or following in _holidays(following.year):
        following += pd.Timedelta(days=1)
    return following


def _in_window(session: pd.Timestamp) -> bool:
    """True if ``session`` is one of the last three sessions of its month."""
    later = session
    for _ in range(WINDOW_SESSIONS):
        later = _next_session(later)
        if later.month != session.month:
            return True
    return False


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target_session = ctx.date.normalize()
        for _ in range(SESSIONS_AHEAD):
            target_session = _next_session(target_session)
        return {TICKER: POSITION if _in_window(target_session) else 0.0}
