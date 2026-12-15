"""Gold Friday weekday effect.

Paper: Hilmola, O.-P. (2026), "Do weekdays still affect daily gold prices?",
Cogent Economics & Finance. doi:10.1080/23322039.2026.2775148

Rules (meta.json "rules"):
1. Decide each session at the close using GC=F daily settlement prices on NYSE
   sessions.
2. On a session that is a Thursday, set the GC=F target weight to +1.0. The
   trade executes at the next session's close, which is normally Friday, so the
   position would start after the Friday return. To capture Friday's return,
   the decision must therefore be made on Wednesday.
3. Correct rule: on each Wednesday session, set the weight to +1.0, which fills
   at Thursday's close. On each Thursday session, keep +1.0. On each Friday
   session, set the weight to 0, which fills at the following session's close.
4. Simplified implementation: hold +1.0 from Thursday's close through Friday's
   close. The weight is +1.0 when the decision date is a Wednesday or Thursday,
   and 0 otherwise.
5. If Thursday is a holiday or Friday is a non-session, use the last session
   before the missing day as the entry and hold through the next session.
6. Remaining capital is held in cash with no interest.

Implementation notes
* The rules contradict themselves about which decision dates carry +1.0. They
  agree on the holding period: long GC=F from Thursday's close to Friday's
  close, so the Friday session's return is the only one held (summary, rule 4's
  first sentence, extraction notes). Orders fill at the next session's close.
  If Wednesday and Thursday decisions were both +1.0, the 0 from the Friday
  decision would fill only at Monday's close, and Monday's return would be held
  too. This file implements the stated holding period. The target is +1.0 on
  the decision two sessions before the held session (normally Wednesday), so
  the trade fills at the close of the session before it (normally Thursday).
  Every other decision is 0, so the decision one session before the held
  session (normally Thursday) closes the position at the held session's close.
* The "held session" is a Friday session or, when Friday is not a session, the
  first session after it (rule 5: enter at the last session before the missing
  Friday and hold through the next session). When Thursday is a holiday, the
  entry is Wednesday's close and the position is held through Friday's close
  (rule 5). Formally, a session is held if the calendar days after the previous
  session up to and including it contain a Friday.
* Spotting holidays a few days ahead needs the NYSE calendar, which is
  published in advance. It is rebuilt here from the standard NYSE holiday rules,
  plus the known one-off closures since 2012. A future unscheduled closure would
  be missed until it is added.
* Prices are not needed for the signal. The rule is purely calendar-based.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "GC=F"
LONG_WEIGHT = 1.0
FRIDAY = 4

# One-off NYSE closures (Hurricane Sandy, national days of mourning).
SPECIAL_CLOSURES = [
    pd.Timestamp(2012, 10, 29),
    pd.Timestamp(2012, 10, 30),
    pd.Timestamp(2018, 12, 5),
    pd.Timestamp(2025, 1, 9),
]

ONE_DAY = pd.Timedelta(days=1)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year, month, 1)
    delta = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=delta + 7 * (n - 1))


def _last_weekday(year: int, month: int, weekday: int) -> pd.Timestamp:
    first = pd.Timestamp(year, month, 1)
    last = pd.Timestamp(year, month, first.days_in_month)
    return last - pd.Timedelta(days=(last.day_of_week - weekday) % 7)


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
    month = (h + l - 7 * m + 114) // 31
    day = (h + l - 7 * m + 114) % 31 + 1
    return pd.Timestamp(year, month, day)


def _observed(day: pd.Timestamp) -> pd.Timestamp:
    if day.day_of_week == 5:
        return day - ONE_DAY
    if day.day_of_week == 6:
        return day + ONE_DAY
    return day


def _holidays(year: int) -> set[pd.Timestamp]:
    hols: set[pd.Timestamp] = set()
    new_year = pd.Timestamp(year, 1, 1)
    if new_year.day_of_week == 6:
        hols.add(new_year + ONE_DAY)
    elif new_year.day_of_week < 5:
        hols.add(new_year)  # a Saturday New Year is not observed on the Friday
    hols.add(_nth_weekday(year, 1, 0, 3))         # Martin Luther King Jr. Day
    hols.add(_nth_weekday(year, 2, 0, 3))         # Presidents' Day
    hols.add(_easter(year) - pd.Timedelta(days=2))  # Good Friday
    hols.add(_last_weekday(year, 5, 0))           # Memorial Day
    if year >= 2022:
        hols.add(_observed(pd.Timestamp(year, 6, 19)))  # Juneteenth
    hols.add(_observed(pd.Timestamp(year, 7, 4)))       # Independence Day
    hols.add(_nth_weekday(year, 9, 0, 1))         # Labor Day
    hols.add(_nth_weekday(year, 11, 3, 4))        # Thanksgiving
    hols.add(_observed(pd.Timestamp(year, 12, 25)))     # Christmas
    hols.update(d for d in SPECIAL_CLOSURES if d.year == year)
    return hols


def _is_session(day: pd.Timestamp) -> bool:
    return day.day_of_week < 5 and day not in _holidays(day.year)


def _next_sessions(day: pd.Timestamp, n: int) -> list[pd.Timestamp]:
    out: list[pd.Timestamp] = []
    d = day
    while len(out) < n:
        d = d + ONE_DAY
        if _is_session(d):
            out.append(d)
    return out


def _is_held_session(session: pd.Timestamp, previous: pd.Timestamp) -> bool:
    """True if the days after ``previous`` up to ``session`` include a Friday."""
    d = previous + ONE_DAY
    while d <= session:
        if d.day_of_week == FRIDAY:
            return True
        d = d + ONE_DAY
    return False


class Strategy(BaseStrategy):
    universe = ["GC=F"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        today = pd.Timestamp(ctx.date).normalize()
        s1, s2 = _next_sessions(today, 2)
        # Enter at s1's close when s2 is the held session; otherwise be flat
        # (which closes the position at the held session's close).
        if _is_held_session(s2, s1):
            return {TICKER: LONG_WEIGHT}
        return {TICKER: 0.0}
