"""Friday-only long on a Central/Eastern Europe ETF (Romanian Friday effect).

Paper: Tilica, E. V. and Oprea, D. S. (2014), "Seasonality in the Romanian Stock
Market: The-day-of-the-Week Effect", Procedia Economics and Finance.
doi:10.1016/s2212-5671(14)00543-7

Rules (meta.json "rules"):
1. Universe: EPOL only, long or flat, weight 0 or 1.
2. Rebalance daily. Orders fill at the next session's close.
3. On a decision date that is a Wednesday, set the target weight to 1.0. The
   fill is Thursday's close.
4. On a decision date that is a Thursday, set the target weight to 0. The fill
   is Friday's close, so the position earns Friday's close-to-close return.
5. On all other decision dates (Monday, Tuesday, Friday), set the target weight
   to 0.
6. If Wednesday or Thursday is a market holiday, use the last session before the
   Friday-holding window: set weight 1 on the session two sessions before
   Friday's session and 0 on the session before it. Simpler fallback: skip that
   week.
7. The strategy is expected to be out of the market about 80% of the time. Cash
   earns nothing.

Implementation notes
* Rules 3-6 are implemented as one test: the target weight is 1 when the
  session two sessions after the decision date is a Friday, and 0 otherwise.
  In a normal week that is exactly "Wednesday -> 1, every other day -> 0".
  If Wednesday is a holiday, Tuesday gets the 1 and Thursday the 0. If
  Thursday is a holiday, Tuesday gets the 1 and Wednesday the 0, so the
  position is held from Wednesday's close to Friday's close, which is the
  Friday session's return. If Friday is a holiday (e.g. Good Friday), there is
  no Friday session and the week is skipped.
* Finding the next sessions needs the NYSE calendar, which ``prices`` does not
  contain. The calendar is published in advance, so the code rebuilds it from
  the standard NYSE holiday rules, plus the two unscheduled closures in the
  backtest period: 2018-12-05 (Bush) and 2025-01-09 (Carter). Any future
  unscheduled closure is unknown in advance and is not anticipated.
* Weight 0 is returned on all other days. When the strategy is already flat,
  this trades nothing and costs nothing.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EPOL"
LONG_WEIGHT = 1.0
FRIDAY = 4
SPECIAL_CLOSURES = frozenset({pd.Timestamp(2018, 12, 5), pd.Timestamp(2025, 1, 9)})


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year, month, 1)
    offset = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def _last_monday_may(year: int) -> pd.Timestamp:
    last = pd.Timestamp(year, 5, 31)
    return last - pd.Timedelta(days=last.day_of_week % 7)


def _observed(day: pd.Timestamp) -> pd.Timestamp:
    if day.day_of_week == 5:
        return day - pd.Timedelta(days=1)
    if day.day_of_week == 6:
        return day + pd.Timedelta(days=1)
    return day


def _easter(y: int) -> pd.Timestamp:
    a, b, c = y % 19, y // 100, y % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = (h + l - 7 * m + 114) % 31 + 1
    return pd.Timestamp(y, month, day)


def _nyse_holidays(year: int) -> set[pd.Timestamp]:
    days = set()
    new_year = pd.Timestamp(year, 1, 1)
    if new_year.day_of_week != 5:  # a Saturday New Year's Day is not observed
        days.add(_observed(new_year))
    days.add(_nth_weekday(year, 1, 0, 3))   # Martin Luther King Jr. Day
    days.add(_nth_weekday(year, 2, 0, 3))   # Washington's Birthday
    days.add(_easter(year) - pd.Timedelta(days=2))  # Good Friday
    days.add(_last_monday_may(year))        # Memorial Day
    if year >= 2022:
        days.add(_observed(pd.Timestamp(year, 6, 19)))  # Juneteenth
    days.add(_observed(pd.Timestamp(year, 7, 4)))       # Independence Day
    days.add(_nth_weekday(year, 9, 0, 1))   # Labor Day
    days.add(_nth_weekday(year, 11, 3, 4))  # Thanksgiving
    days.add(_observed(pd.Timestamp(year, 12, 25)))     # Christmas
    return days | {d for d in SPECIAL_CLOSURES if d.year == year}


def _next_sessions(t: pd.Timestamp, n: int) -> list[pd.Timestamp]:
    holidays = _nyse_holidays(t.year) | _nyse_holidays(t.year + 1)
    sessions = []
    day = t
    while len(sessions) < n:
        day = day + pd.Timedelta(days=1)
        if day.day_of_week < 5 and day not in holidays:
            sessions.append(day)
    return sessions


class Strategy(BaseStrategy):
    universe = ["EPOL"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        t = pd.Timestamp(ctx.date)
        if t.tz is not None:
            t = t.tz_localize(None)
        t = t.normalize()
        second_next = _next_sessions(t, 2)[1]
        if second_next.day_of_week == FRIDAY:
            return {TICKER: LONG_WEIGHT}
        return {TICKER: 0.0}
