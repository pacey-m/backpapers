"""Weekend short on US equity index futures.

Paper: Robins, R. P. and Smith, G. P. (2016), "No More Weekend Effect",
Critical Finance Review. doi:10.1561/104.00000038

Rules (meta.json "rules"):
1. Universe: ES=F, NQ=F, RTY=F. Rebalance daily on each NYSE session.
2. On each decision date, check whether the next NYSE session is the last
   session of its calendar week (it is followed by a session in a later week).
   For a normal week this means the decision date is Thursday, and the target
   position is entered at Friday's close.
3. If so, set target weights to -1/3 for each of ES=F, NQ=F and RTY=F (gross
   exposure 1.0).
4. Otherwise, including on the decision date that is itself the last session
   of the week (Friday), set all weights to 0. This flattens the position at
   the next session's close, which is Monday's close.
5. The position therefore earns the return from Friday's close to Monday's
   close, a short weekend holding, and is flat Monday through Thursday.
6. In holiday weeks, the last NYSE session of the week replaces Friday. Short
   from that session's close to the next session's close.
7. No leverage beyond this and no stops. Cash earns nothing.

Implementation notes
* ``prices`` ends at the decision date, so the next sessions are found from
  the NYSE holiday rules (published in advance, so not look-ahead): New Year's
  Day, Martin Luther King Jr. Day, Washington's Birthday, Good Friday, Memorial
  Day, Juneteenth (from 2022), Independence Day, Labor Day, Thanksgiving and
  Christmas, with NYSE's weekend observance rules (a Saturday New Year's Day is
  not observed). The known one-off closures in the test period (2018-12-05 and
  2025-01-09) are included; a future unscheduled closure would not be known.
* Calendar weeks run Monday to Sunday. The next session n is "last of its week"
  when the session after n falls in a later week.
* Weights are returned explicitly every day (-1/3 each on entry days, 0
  otherwise); re-sending zeros while flat trades nothing.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WEIGHT = -1.0 / 3.0
SPECIAL_CLOSURES = (pd.Timestamp("2018-12-05"), pd.Timestamp("2025-01-09"))


def _easter(y: int) -> pd.Timestamp:
    a = y % 19
    b, c = divmod(y, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = (h + l - 7 * m + 114) % 31 + 1
    return pd.Timestamp(y, month, day)


def _nth_weekday(y: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(y, month, 1)
    delta = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=delta + 7 * (n - 1))


def _observed(day: pd.Timestamp) -> pd.Timestamp:
    if day.day_of_week == 5:
        return day - pd.Timedelta(days=1)
    if day.day_of_week == 6:
        return day + pd.Timedelta(days=1)
    return day


def _holidays(y: int) -> set[pd.Timestamp]:
    out = set(SPECIAL_CLOSURES)
    new_year = pd.Timestamp(y, 1, 1)
    if new_year.day_of_week == 6:
        out.add(new_year + pd.Timedelta(days=1))
    elif new_year.day_of_week != 5:
        out.add(new_year)
    out.add(_nth_weekday(y, 1, 0, 3))   # MLK Day
    out.add(_nth_weekday(y, 2, 0, 3))   # Washington's Birthday
    out.add(_easter(y) - pd.Timedelta(days=2))   # Good Friday
    may31 = pd.Timestamp(y, 5, 31)
    out.add(may31 - pd.Timedelta(days=may31.day_of_week % 7))   # Memorial Day
    if y >= 2022:
        out.add(_observed(pd.Timestamp(y, 6, 19)))   # Juneteenth
    out.add(_observed(pd.Timestamp(y, 7, 4)))   # Independence Day
    out.add(_nth_weekday(y, 9, 0, 1))   # Labor Day
    out.add(_nth_weekday(y, 11, 3, 4))  # Thanksgiving
    out.add(_observed(pd.Timestamp(y, 12, 25)))   # Christmas
    return out


def _next_session(day: pd.Timestamp) -> pd.Timestamp:
    d = day + pd.Timedelta(days=1)
    while d.day_of_week >= 5 or d in _holidays(d.year):
        d = d + pd.Timedelta(days=1)
    return d


def _week_start(day: pd.Timestamp) -> pd.Timestamp:
    return day - pd.Timedelta(days=int(day.day_of_week))


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "RTY=F"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        today = pd.Timestamp(ctx.date).normalize()
        nxt = _next_session(today)
        after = _next_session(nxt)
        enter = _week_start(after) > _week_start(nxt)
        w = WEIGHT if enter else 0.0
        return {t: float(w) for t in self.universe}
