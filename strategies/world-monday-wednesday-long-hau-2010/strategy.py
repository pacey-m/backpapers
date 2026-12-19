"""Long world equities on Monday and Wednesday sessions.

Paper: Le Long Hau (2010), "Day-Of-The-Week Effects in Different Stock Markets:
New Evidence on Model-Dependency in Testing Seasonalities in Stock Returns",
DEPOCEN Working Paper.

Rules (meta.json "rules"):
1. Instrument: URTH, long only, weight +1.0 or 0.
2. Goal: be long over the return of each Monday session (previous close to
   Monday close) and each Wednesday session (previous close to Wednesday close),
   and hold cash otherwise.
3. Because orders decided on session d fill at the close of session d+1 and
   earn the return from d+1 to d+2, set the target weight on each decision date
   as follows. If the session two sessions ahead (d+2) falls on a Monday or a
   Wednesday, the target is 1.0; otherwise it is 0.
4. In practice: the strategy buys at the Friday close (decided Thursday) and
   sells at the Monday close (decided Friday). It buys at the Tuesday close
   (decided Monday) and sells at the Wednesday close (decided Tuesday). It is
   flat from Wednesday close to Friday close and from Monday close to Tuesday
   close.
5. If a holiday shifts the calendar, use the actual weekday of the session whose
   return is being captured (the session two sessions after the decision date).
   Because the previous session's close is the entry, a Monday holiday means the
   Tuesday session is the first of the week and it does not count as a Monday.
6. Rebalance daily. Cash earns nothing.

Implementation notes
* ``prices`` never contains future sessions, so the session d+2 is found from
  the NYSE holiday schedule (published in advance, so not look-ahead), coded
  here from the exchange's standing rules: New Year's Day (Sunday -> Monday;
  no make-up day when it falls on a Saturday), Martin Luther King Jr. Day,
  Washington's Birthday, Good Friday, Memorial Day, Juneteenth (from 2022),
  Independence Day, Labor Day, Thanksgiving and Christmas (Saturday -> Friday,
  Sunday -> Monday), plus the known one-off closures (2012-10-29/30,
  2018-12-05, 2025-01-09). An unannounced future special closure cannot be
  anticipated.
* The target (1.0 or 0.0) is returned on every session; with a single asset at
  1.0 or 0 there is no drift, so re-sending the same target costs nothing.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "URTH"
LONG_WEEKDAYS = (0, 2)  # Monday, Wednesday
SESSIONS_AHEAD = 2
SPECIAL_CLOSURES = {
    pd.Timestamp(2012, 10, 29),
    pd.Timestamp(2012, 10, 30),
    pd.Timestamp(2018, 12, 5),
    pd.Timestamp(2025, 1, 9),
}


def _easter(year: int) -> pd.Timestamp:
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month, day = divmod(h + l - 7 * m + 114, 31)
    return pd.Timestamp(year, month, day + 1)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year, month, 1)
    offset = (weekday - first.day_of_week) % 7 + 7 * (n - 1)
    return first + pd.Timedelta(days=offset)


def _last_weekday(year: int, month: int, weekday: int) -> pd.Timestamp:
    last = pd.Timestamp(year, month, 1) + pd.offsets.MonthEnd(0)
    return last - pd.Timedelta(days=(last.day_of_week - weekday) % 7)


def _observed(day: pd.Timestamp) -> pd.Timestamp:
    if day.day_of_week == 5:
        return day - pd.Timedelta(days=1)
    if day.day_of_week == 6:
        return day + pd.Timedelta(days=1)
    return day


def _nyse_holidays(year: int) -> set[pd.Timestamp]:
    hols: set[pd.Timestamp] = set()
    new_year = pd.Timestamp(year, 1, 1)
    if new_year.day_of_week == 6:
        hols.add(new_year + pd.Timedelta(days=1))
    elif new_year.day_of_week != 5:
        hols.add(new_year)
    hols.add(_nth_weekday(year, 1, 0, 3))   # Martin Luther King Jr. Day
    hols.add(_nth_weekday(year, 2, 0, 3))   # Washington's Birthday
    hols.add(_easter(year) - pd.Timedelta(days=2))  # Good Friday
    hols.add(_last_weekday(year, 5, 0))     # Memorial Day
    if year >= 2022:
        hols.add(_observed(pd.Timestamp(year, 6, 19)))  # Juneteenth
    hols.add(_observed(pd.Timestamp(year, 7, 4)))       # Independence Day
    hols.add(_nth_weekday(year, 9, 0, 1))   # Labor Day
    hols.add(_nth_weekday(year, 11, 3, 4))  # Thanksgiving
    hols.add(_observed(pd.Timestamp(year, 12, 25)))     # Christmas
    return hols


def _is_session(day: pd.Timestamp) -> bool:
    if day.day_of_week >= 5 or day in SPECIAL_CLOSURES:
        return False
    return day not in _nyse_holidays(day.year)


def _session_ahead(date: pd.Timestamp, n: int) -> pd.Timestamp:
    day = pd.Timestamp(date.year, date.month, date.day)
    found = 0
    while found < n:
        day = day + pd.Timedelta(days=1)
        if _is_session(day):
            found += 1
    return day


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target_session = _session_ahead(ctx.date, SESSIONS_AHEAD)
        long = target_session.day_of_week in LONG_WEEKDAYS
        return {TICKER: 1.0 if long else 0.0}
