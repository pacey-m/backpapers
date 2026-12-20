"""Monday effect in small caps: short IWM, long SPY over the weekend-to-Monday window.

Paper: Abu Bakar, A., Siganos, A. and Vagenas-Nanos, E. (2014), "Does Mood
Explain the Monday Effect?", Journal of Forecasting. doi:10.1002/for.2305

Rules (meta.json "rules"):
1. Universe: IWM (short leg) and SPY (long leg). Daily decisions; trades fill
   at the next session's close.
2. Thursday decision (the session before a Friday): target weights IWM = -0.5,
   SPY = +0.5. This fills at Friday's close.
3. Friday decision: target weights IWM = 0, SPY = 0. This fills at Monday's
   close, so the position is held from Friday close to Monday close and earns
   the Monday return.
4. All other decision days: target weights 0 for both.
5. If the next session after Friday is not a Monday because of a holiday, still
   exit at the next session's close.
6. If Friday is a holiday, the 'Thursday' decision falls on the last session
   before the weekend and the 'Friday' decision falls on the first session
   after it, which is Monday. The coder should define the entry as the last
   session of the week and the exit at the next session's close.
7. Gross exposure is 1.0 while the position is held. The strategy is in the
   market about one day a week.

Implementation notes
* Following rule 6, the position is entered (filled) at the close of the last
  session of each week and exited (filled) at the close of the next session.
  With the one-session execution lag this means:
  - entry decision on session t whose NEXT session is the last session of its
    week -> IWM -0.5, SPY +0.5;
  - every other decision (including the week's last session, ctx.is_week_end)
    -> 0 for both, so the position bought at the week's last close is sold at
    the next session's close.
* "Is the next session the last of its week" needs the NYSE calendar one and
  two sessions ahead, which ctx does not provide. The NYSE holiday schedule is
  published in advance, so it is rebuilt here from the standard rules (New
  Year's Day with no Saturday observance, MLK Day, Presidents' Day, Good
  Friday, Memorial Day, Juneteenth from 2022, Independence Day, Labor Day,
  Thanksgiving, Christmas; Saturday holidays observed on Friday, Sunday ones on
  Monday) plus the known unscheduled closures since 2018 (2018-12-05 and
  2025-01-09). An unscheduled closure announced later than that is not known
  in advance and could shift one entry by a session.
* In the (practically non-existent) case of a one-session week, the entry
  signal takes priority and the position is simply held through.
* Re-sending zero weights on flat days trades nothing and costs nothing.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT_LEG = "IWM"
LONG_LEG = "SPY"
LEG_WEIGHT = 0.5
SPECIAL_CLOSURES = (pd.Timestamp("2018-12-05"), pd.Timestamp("2025-01-09"))


def _easter(year: int) -> pd.Timestamp:
    """Gregorian Easter Sunday (anonymous Gregorian algorithm)."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    ll = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * ll) // 451
    month = (h + ll - 7 * m + 114) // 31
    day = (h + ll - 7 * m + 114) % 31 + 1
    return pd.Timestamp(year=year, month=month, day=day)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def _observed(d: pd.Timestamp) -> pd.Timestamp:
    if d.day_of_week == 5:
        return d - pd.Timedelta(days=1)
    if d.day_of_week == 6:
        return d + pd.Timedelta(days=1)
    return d


def _holidays(year: int) -> set[pd.Timestamp]:
    days: set[pd.Timestamp] = set()
    new_year = pd.Timestamp(year=year, month=1, day=1)
    if new_year.day_of_week != 5:  # NYSE does not observe a Saturday New Year's Day
        days.add(_observed(new_year))
    days.add(_nth_weekday(year, 1, 0, 3))   # MLK Day
    days.add(_nth_weekday(year, 2, 0, 3))   # Presidents' Day
    days.add(_easter(year) - pd.Timedelta(days=2))  # Good Friday
    may31 = pd.Timestamp(year=year, month=5, day=31)
    days.add(may31 - pd.Timedelta(days=may31.day_of_week))  # Memorial Day
    if year >= 2022:
        days.add(_observed(pd.Timestamp(year=year, month=6, day=19)))  # Juneteenth
    days.add(_observed(pd.Timestamp(year=year, month=7, day=4)))
    days.add(_nth_weekday(year, 9, 0, 1))   # Labor Day
    days.add(_nth_weekday(year, 11, 3, 4))  # Thanksgiving
    days.add(_observed(pd.Timestamp(year=year, month=12, day=25)))
    days.update(s for s in SPECIAL_CLOSURES if s.year == year)
    return days


def _next_session(d: pd.Timestamp, holidays: set[pd.Timestamp]) -> pd.Timestamp:
    n = d + pd.Timedelta(days=1)
    while n.day_of_week >= 5 or n in holidays:
        n = n + pd.Timedelta(days=1)
    return n


def _week_start(d: pd.Timestamp) -> pd.Timestamp:
    return d - pd.Timedelta(days=d.day_of_week)


class Strategy(BaseStrategy):
    universe = ["IWM", "SPY"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        t = pd.Timestamp(ctx.date).normalize()
        holidays = _holidays(t.year) | _holidays(t.year + 1)
        nxt = _next_session(t, holidays)
        after = _next_session(nxt, holidays)
        next_is_week_end = _week_start(after) != _week_start(nxt)
        if next_is_week_end:
            return {SHORT_LEG: -LEG_WEIGHT, LONG_LEG: LEG_WEIGHT}
        return {SHORT_LEG: 0.0, LONG_LEG: 0.0}
