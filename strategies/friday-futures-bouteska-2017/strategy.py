"""Friday effect transferred to non-equity futures.

Paper: Bouteska, A. and Regaieg, B. (2017), "Financial market anomalies:
evidence from Tunisia stock market", Asian Journal of Empirical Research 7(9),
238-250. doi:10.18488/journal.1007/2017.7.9/1007.9.238.250

The paper studies only the Tunisian stock index. Applying its Friday result to
these futures is an exploratory transfer, not a replication.

Rules (meta.json "rules"):
1. Trade six futures (ZN=F, GC=F, CL=F, HG=F, ZC=F, 6E=F), each with a weight of
   +1/6 of NAV when invested, for a total notional of 100% (our choice of
   markets and weights; the paper studies only the Tunisian stock index).
2. Each week, hold the basket long for the daily return of the Friday session
   only, measured from the close of the session before it to Friday's close.
   This carries over the paper's finding that Friday had the strongest daily
   return of the five weekdays on the Tunisian index.
3. Because orders execute at the next session's close, on each decision date t
   find the next two scheduled NYSE sessions after t. If the second of them is a
   Friday, set every weight to +1/6. The position is then entered at the close
   of the session before that Friday (our choice of execution timing). This is
   normally a Wednesday decision filled at Thursday's close.
4. On every other decision date set all weights to 0. The decision made the
   session before Friday therefore closes the position at Friday's close. A week
   whose Friday is an exchange holiday has no trade. The basket is out of the
   market about four sessions in five (our choice for the handling of holidays).

Implementation notes
* Only the decision date and a holiday calendar are used; there is no price
  signal. A scheduled session is a weekday that is not a scheduled NYSE holiday.
  Half days count as sessions. Unscheduled closures are not included, so they
  can shift a trade by one session.
* New Year's Day on a Sunday is observed on Monday; on a Saturday it is not
  observed. Juneteenth applies from 2022. Juneteenth, Independence Day and
  Christmas move from Saturday to Friday and from Sunday to Monday.
* An explicit weight is returned for every ticker on every decision date. A
  ticker with no price on the decision date gets 0; the others stay at 1/6.
* lookback = 5: only the latest price is inspected.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 1.0 / 6.0
SESSIONS_AHEAD = 2
MONDAY = 0
THURSDAY = 3
FRIDAY = 4
SATURDAY = 5
SUNDAY = 6
JUNETEENTH_FIRST_YEAR = 2022


def _date(year: int, month: int, day: int) -> pd.Timestamp:
    return pd.Timestamp(year=year, month=month, day=day)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = _date(year, month, 1)
    offset = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def _observed(day: pd.Timestamp) -> pd.Timestamp:
    if day.day_of_week == SATURDAY:
        return day - pd.Timedelta(days=1)
    if day.day_of_week == SUNDAY:
        return day + pd.Timedelta(days=1)
    return day


def _easter_sunday(year: int) -> pd.Timestamp:
    """Gregorian Easter (anonymous algorithm)."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    el = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * el) // 451
    month, day = divmod(h + el - 7 * m + 114, 31)
    return _date(year, month, day + 1)


def _holidays(year: int) -> set[pd.Timestamp]:
    last_of_may = _date(year, 5, 31)
    days = {
        _nth_weekday(year, 1, MONDAY, 3),     # Martin Luther King Jr. Day
        _nth_weekday(year, 2, MONDAY, 3),     # Presidents' Day
        _easter_sunday(year) - pd.Timedelta(days=2),  # Good Friday
        last_of_may - pd.Timedelta(days=last_of_may.day_of_week),  # Memorial Day
        _observed(_date(year, 7, 4)),         # Independence Day
        _nth_weekday(year, 9, MONDAY, 1),     # Labor Day
        _nth_weekday(year, 11, THURSDAY, 4),  # Thanksgiving
        _observed(_date(year, 12, 25)),       # Christmas
    }
    new_year = _date(year, 1, 1)
    if new_year.day_of_week != SATURDAY:
        days.add(_observed(new_year))
    if year >= JUNETEENTH_FIRST_YEAR:
        days.add(_observed(_date(year, 6, 19)))
    return days


def _next_session(day: pd.Timestamp) -> pd.Timestamp:
    day = day + pd.Timedelta(days=1)
    while day.day_of_week >= SATURDAY or day in _holidays(day.year):
        day = day + pd.Timedelta(days=1)
    return day


class Strategy(BaseStrategy):
    universe = ["ZN=F", "GC=F", "CL=F", "HG=F", "ZC=F", "6E=F"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        session = ctx.date.normalize()
        for _ in range(SESSIONS_AHEAD):
            session = _next_session(session)
        invest = session.day_of_week == FRIDAY

        latest = prices.iloc[-1]
        return {
            t: (SLICE if invest and pd.notna(latest[t]) else 0.0)
            for t in self.universe
        }
