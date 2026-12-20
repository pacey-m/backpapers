"""Monday effect in Australian equities (EWA): hold from the last close of the
week to the first close of the next week.

Paper: Liu, B. and Li, B. (2010), "Day-of-the-week effects: another evidence
from top 50 Australian stocks", Griffith Research Online.
http://hdl.handle.net/10072/35064

Rules (meta.json "rules"):
1. Decide each session. Let the decision date's weekday be W, taken from the
   session date.
2. If the decision date is a Thursday, or the last session before a Friday that
   is a market holiday, set EWA target weight to 1.0. This fills at the next
   session's close, which is the Friday close.
3. If the decision date is a Friday, set the EWA weight to 0. This fills at the
   Monday close, so the position earns the Friday-close to Monday-close return.
4. On all other days, target weight 0.
5. Simplification: enter at the close of the session preceding the last session
   of the week and exit at the close of the first session of the next week; if
   Friday is a holiday, treat the last session of the week as Friday. The
   position is in the market roughly 20% of the time and in cash otherwise.

Implementation notes
* Rules 2-3 conflict when Friday is a holiday: the session before the holiday
  is Thursday, which is then the last session of the week. Following rule 5 and
  the extraction notes, the general reading is used: the entry decision
  (weight 1.0) is the second-to-last session of the week, so the order fills at
  the last session's close; the decision on the last session of the week
  (``ctx.is_week_end``) sets 0, which fills at the first session of the next
  week. Every other session targets 0, which trades nothing when already flat.
* In a normal week this is exactly "Thursday -> 1, Friday -> 0". In a week with
  a Friday holiday the entry decision is Wednesday and the exit decision
  Thursday; in a Thanksgiving week (Thursday closed) the entry decision is
  Wednesday and the exit decision Friday.
* Knowing whether the next session is the week's last needs the NYSE calendar,
  which is published in advance (not look-ahead). ``ctx`` only flags the
  decision date itself, so the regular NYSE holidays are computed here, plus the
  two unscheduled closures since 2018 (2018-12-05 and 2025-01-09). A future
  unscheduled closure cannot be anticipated.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EWA"
LONG_WEIGHT = 1.0
SPECIAL_CLOSURES = {pd.Timestamp("2018-12-05"), pd.Timestamp("2025-01-09")}


def _easter(year: int) -> pd.Timestamp:
    """Gregorian Easter Sunday (anonymous Gregorian algorithm)."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = (h + l - 7 * m + 114) % 31 + 1
    return pd.Timestamp(year, month, day)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year, month, 1)
    offset = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def _last_weekday(year: int, month: int, weekday: int) -> pd.Timestamp:
    last = pd.Timestamp(year, month, 1) + pd.offsets.MonthEnd(1)
    return last - pd.Timedelta(days=(last.day_of_week - weekday) % 7)


def _observed(d: pd.Timestamp) -> pd.Timestamp:
    if d.day_of_week == 5:
        return d - pd.Timedelta(days=1)
    if d.day_of_week == 6:
        return d + pd.Timedelta(days=1)
    return d


def _holidays(year: int) -> set[pd.Timestamp]:
    days = {
        _nth_weekday(year, 1, 0, 3),          # Martin Luther King Jr. Day
        _nth_weekday(year, 2, 0, 3),          # Presidents' Day
        _easter(year) - pd.Timedelta(days=2),  # Good Friday
        _last_weekday(year, 5, 0),            # Memorial Day
        _observed(pd.Timestamp(year, 7, 4)),  # Independence Day
        _nth_weekday(year, 9, 0, 1),          # Labor Day
        _nth_weekday(year, 11, 3, 4),         # Thanksgiving
        _observed(pd.Timestamp(year, 12, 25)),  # Christmas
    }
    new_year = pd.Timestamp(year, 1, 1)
    if new_year.day_of_week != 5:  # Saturday New Year's Day is not observed
        days.add(_observed(new_year))
    if year >= 2022:
        days.add(_observed(pd.Timestamp(year, 6, 19)))  # Juneteenth
    return days | {d for d in SPECIAL_CLOSURES if d.year == year}


def _is_session(d: pd.Timestamp) -> bool:
    return d.day_of_week < 5 and d not in _holidays(d.year)


def _next_session(d: pd.Timestamp) -> pd.Timestamp:
    n = d + pd.Timedelta(days=1)
    while not _is_session(n):
        n = n + pd.Timedelta(days=1)
    return n


def _week_start(d: pd.Timestamp) -> pd.Timestamp:
    return d - pd.Timedelta(days=d.day_of_week)


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.is_week_end:
            return {TICKER: 0.0}  # exit: fills at the first close of next week
        t = pd.Timestamp(ctx.date).normalize()
        n1 = _next_session(t)
        n2 = _next_session(n1)
        second_to_last = (_week_start(n1) == _week_start(t)
                          and _week_start(n2) != _week_start(n1))
        return {TICKER: LONG_WEIGHT if second_to_last else 0.0}
