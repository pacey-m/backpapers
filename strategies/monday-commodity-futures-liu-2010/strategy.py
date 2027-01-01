"""Monday rule carried over to energy and metals futures (our extension).

Paper: Liu, B. and Li, B. (2010), "Day-of-the-week effects: another evidence from
top 50 Australian stocks", European Journal of Economics, Finance and
Administrative Sciences 24. http://hdl.handle.net/10072/35064
(The paper tests Australian stocks only; applying it to futures is our extension.)

Rules (meta.json "rules"):
1. Trade five futures (CL=F, BZ=F, HG=F, GC=F, SI=F) as one basket. When
   invested, each has a long weight of +20% of NAV, for 100% gross notional
   exposure. The markets and weights are our choice; the paper tests only
   Australian stocks.
2. The Monday return is the return from the close of the previous trading day to
   Monday's close. To earn it, on each daily decision date t find the second NYSE
   session after t, using the exchange holiday calendar. If that session is a
   Monday, set the long weights, which trade at the close of the session in
   between (normally Friday).
3. On every other decision date set all five weights to zero. The decision made on
   the session before a Monday therefore closes the position at Monday's close,
   and the other weekdays' returns are never held. There is no short leg.
4. If Monday is an exchange holiday, take no position for that week and do not
   move the trade to Tuesday (our choice). Apply no price signal, filter, stop or
   volatility scaling. The basket is expected to be out of the market on about 80%
   or more of sessions.

Implementation notes
* The NYSE calendar is built from dates alone: weekends, New Year's Day (a Sunday
  holiday moves to Monday; a Saturday one is not observed), Martin Luther King
  Day, Presidents' Day, Good Friday, Memorial Day, Juneteenth (from 2022),
  Independence Day, Labor Day, Thanksgiving, Christmas, and the special closures
  of 2018-12-05 and 2025-01-09.
* A Monday holiday needs no separate test: it is not a session, so the second
  session after t is then not a Monday.
* A market with no price on t gets weight 0; its share is not redistributed.
* An explicit target (long or zero) is returned on every decision date.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.20
MONDAY = 0
THURSDAY = 3
SATURDAY = 5
SUNDAY = 6
JUNETEENTH_FIRST_YEAR = 2022
SPECIAL_CLOSURES = ((2018, 12, 5), (2025, 1, 9))


def _date(year: int, month: int, day: int) -> pd.Timestamp:
    return pd.Timestamp(year=year, month=month, day=day)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = _date(year, month, 1)
    offset = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def _nearest_weekday(day: pd.Timestamp) -> pd.Timestamp:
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


def _holidays(year: int) -> list[pd.Timestamp]:
    new_year = _date(year, 1, 1)
    if new_year.day_of_week == SUNDAY:
        new_year = new_year + pd.Timedelta(days=1)
    may_end = _date(year, 5, 31)
    days = [
        new_year,
        _nth_weekday(year, 1, MONDAY, 3),                   # Martin Luther King Day
        _nth_weekday(year, 2, MONDAY, 3),                   # Presidents' Day
        _easter_sunday(year) - pd.Timedelta(days=2),        # Good Friday
        may_end - pd.Timedelta(days=may_end.day_of_week),   # Memorial Day
        _nearest_weekday(_date(year, 7, 4)),                # Independence Day
        _nth_weekday(year, 9, MONDAY, 1),                   # Labor Day
        _nth_weekday(year, 11, THURSDAY, 4),                # Thanksgiving
        _nearest_weekday(_date(year, 12, 25)),              # Christmas
    ]
    if year >= JUNETEENTH_FIRST_YEAR:
        days.append(_nearest_weekday(_date(year, 6, 19)))
    days.extend(_date(y, m, d) for y, m, d in SPECIAL_CLOSURES if y == year)
    return days


def _next_session(day: pd.Timestamp) -> pd.Timestamp:
    nxt = day + pd.Timedelta(days=1)
    while nxt.day_of_week >= SATURDAY or nxt in _holidays(nxt.year):
        nxt = nxt + pd.Timedelta(days=1)
    return nxt


class Strategy(BaseStrategy):
    universe = ["CL=F", "BZ=F", "HG=F", "GC=F", "SI=F"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        second = _next_session(_next_session(ctx.date.normalize()))
        invest = second.day_of_week == MONDAY
        close = prices.iloc[-1]
        return {
            t: (SLICE if invest and pd.notna(close[t]) else 0.0)
            for t in self.universe
        }
