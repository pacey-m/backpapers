"""Friday effect on an Africa ETF (Nigerian day-of-week proxy).

Paper: Onoh, J. O. and Ndu-Okereke, O. E. (2016), "Day of the Week Effect:
Evidence from the Nigerian Stock Exchange", SSRN working paper 2865131.

Rules (meta.json "rules"):
1. Run daily. Decisions are made at each session close, and trades fill at the
   next session's close.
2. On the close of a Wednesday (or, if Wednesday is a holiday, the last session
   before Thursday), set the AFK weight to +1.0. It fills at Thursday's close,
   so the position earns the Thursday-close to Friday-close return.
3. On the close of a Thursday, set the AFK weight to 0. It fills at Friday's
   close.
4. On all other days return no change.
5. If Thursday or Friday is a holiday, hold through to the close of the last
   session of that week: set the weight to 0 on the decision date that precedes
   the last session of the week. Cash earns nothing.
6. The position is expected to be out of the market about 80% of the time.

Implementation notes
* Reading of the rules (one rule that covers rules 2, 3 and 5): the position
  earns the return of the last session of each week. In a normal week that
  session is Friday.
  - Exit: on decision date t, if the next session is the last session of its
    week, set AFK to 0. That is Thursday normally, and the session before the
    last one when Friday is a holiday.
  - Entry: otherwise, if the session after next is the last session of its week
    and falls in the same week as the next session, set AFK to +1.0. That is
    Wednesday normally, and Tuesday when Wednesday is a holiday.
  - Otherwise return None (no change).
  When Thursday is a holiday (Thanksgiving), this enters on Tuesday and exits on
  Wednesday, so the position still earns exactly the Friday session. When Friday
  is a holiday, it earns the Thursday session, which is the week's last session
  (rule 5). Taken literally, rule 2 would enter on Wednesday in those weeks, and
  that entry could not then be held through the last session of the week.
* The next sessions come from the NYSE holiday rules, computed in code because
  the published calendar is known in advance. The rules cover New Year, MLK Day,
  Presidents' Day, Good Friday, Memorial Day, Juneteenth (from 2022),
  Independence Day, Labor Day, Thanksgiving and Christmas, observed as the NYSE
  observes them. Two known unscheduled closures are listed too: 2018-12-05 and
  2025-01-09. A future unscheduled closure would not be known in advance, so
  that week's timing would be off by one session.
* The signal uses the calendar only. ``prices`` is not used beyond the call
  itself, so lookback is minimal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "AFK"
LONG_WEIGHT = 1.0
SPECIAL_CLOSURES = frozenset({(2018, 12, 5), (2025, 1, 9)})
ONE_DAY = pd.Timedelta(days=1)


def _ymd(ts: pd.Timestamp) -> tuple[int, int, int]:
    return (ts.year, ts.month, ts.day)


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


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year, month, 1)
    offset = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def _last_weekday(year: int, month: int, weekday: int) -> pd.Timestamp:
    last = pd.Timestamp(year, month, 1) + pd.offsets.MonthEnd(0)
    return last - pd.Timedelta(days=(last.day_of_week - weekday) % 7)


def _observed(year: int, month: int, day: int) -> pd.Timestamp:
    ts = pd.Timestamp(year, month, day)
    if ts.day_of_week == 5:
        return ts - ONE_DAY
    if ts.day_of_week == 6:
        return ts + ONE_DAY
    return ts


def _holidays(year: int) -> set[tuple[int, int, int]]:
    days = [
        _nth_weekday(year, 1, 0, 3),      # Martin Luther King Jr. Day
        _nth_weekday(year, 2, 0, 3),      # Washington's Birthday
        _easter(year) - 2 * ONE_DAY,      # Good Friday
        _last_weekday(year, 5, 0),        # Memorial Day
        _observed(year, 7, 4),            # Independence Day
        _nth_weekday(year, 9, 0, 1),      # Labor Day
        _nth_weekday(year, 11, 3, 4),     # Thanksgiving
        _observed(year, 12, 25),          # Christmas
    ]
    new_year = pd.Timestamp(year, 1, 1)
    if new_year.day_of_week == 6:
        days.append(new_year + ONE_DAY)
    elif new_year.day_of_week < 5:
        days.append(new_year)
    if year >= 2022:
        days.append(_observed(year, 6, 19))  # Juneteenth
    return {_ymd(d) for d in days} | set(SPECIAL_CLOSURES)


def _is_session(ts: pd.Timestamp) -> bool:
    return ts.day_of_week < 5 and _ymd(ts) not in _holidays(ts.year)


def _next_session(ts: pd.Timestamp) -> pd.Timestamp:
    d = ts + ONE_DAY
    while not _is_session(d):
        d = d + ONE_DAY
    return d


def _week_start(ts: pd.Timestamp) -> pd.Timestamp:
    return ts - pd.Timedelta(days=ts.day_of_week)


def _is_week_last(session: pd.Timestamp) -> bool:
    return _week_start(_next_session(session)) != _week_start(session)


class Strategy(BaseStrategy):
    universe = ["AFK"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        t = pd.Timestamp(ctx.date)
        if t.tzinfo is not None:
            t = t.tz_localize(None)
        t = t.normalize()

        n1 = _next_session(t)
        if _is_week_last(n1):
            return {TICKER: 0.0}
        n2 = _next_session(n1)
        if _is_week_last(n2) and _week_start(n2) == _week_start(n1):
            return {TICKER: LONG_WEIGHT}
        return None
