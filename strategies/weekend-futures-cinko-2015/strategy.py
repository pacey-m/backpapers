"""Weekend effect in non-equity futures (long Friday, short Monday).

Paper: Cinko, M., Avci, E., Aybars, A. and Oner, M. (2015), "Analyzing the
Existence of the Day of the Week Effect in Selected Developed Country Stock
Exchanges", International Journal of Economics and Finance 7(5), 96-108.
doi:10.5539/ijef.v7n5p96

Rules (meta.json "rules"):
1. Trade ten futures: ZN=F, ZB=F, GC=F, HG=F, CL=F, ZC=F, ZS=F, 6E=F, 6J=F and
   6A=F (our choice of markets; the paper studies stock indices).
2. A weekday's return is the close-to-close return of the session that falls on
   that weekday, measured from the previous session's close. The Friday return
   therefore runs from Thursday's close to Friday's close, and the Monday return
   from Friday's close to Monday's close.
3. Following the traditional weekend pattern, be long over each Monday-labelled
   loss leg in reverse: hold every market long for the Friday return, short for
   the Monday return, and flat for the Tuesday, Wednesday and Thursday returns.
   No other signal, filter or stop is used.
4. The rule runs daily. Because an order decided on session t fills at the close
   of the next session s1, the target set on t is the position for the return
   from the close of s1 to the close of the following session s2. s1 and s2 are
   the next two scheduled NYSE sessions after t, taken from the standard holiday
   calendar. The target is long if s2 is a Friday, short if s2 is a Monday, and
   zero otherwise (our timing implementation). In a normal week this means long
   when decided on Wednesday, short when decided on Thursday and flat when
   decided on any other day. If Friday or Monday is a holiday, there is no
   position for that missing weekday.
5. Each market gets the same absolute weight of 10% of NAV (our choice): +0.10
   each when long and -0.10 each when short, for a gross exposure of 100%. The
   book is out of the market about three days in five.

Implementation notes
* Rule 3 is read as: long for the Friday return, short for the Monday return,
  flat for the Tuesday, Wednesday and Thursday returns.
* An explicit target for all ten markets is returned on every session, zeros
  included.
* The scheduled NYSE holidays are built from their calendar definitions: New
  Year's Day (a Sunday holiday moves to Monday; a Saturday one is not observed),
  Martin Luther King Jr. Day, Presidents' Day, Good Friday, Memorial Day,
  Juneteenth (from 2022), Independence Day, Labor Day, Thanksgiving and
  Christmas. Juneteenth, Independence Day and Christmas move to the nearest
  workday. Unscheduled closures are not anticipated.
* A market with no price on the decision date gets weight 0; the others keep
  their 0.10.
* No history is needed, so lookback = 1.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WEIGHT = 0.10
MONDAY = 0
THURSDAY = 3
FRIDAY = 4
SATURDAY = 5
SUNDAY = 6
JUNETEENTH_FIRST_YEAR = 2022


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def _nearest_workday(day: pd.Timestamp) -> pd.Timestamp:
    if day.day_of_week == SATURDAY:
        return day - pd.Timedelta(days=1)
    if day.day_of_week == SUNDAY:
        return day + pd.Timedelta(days=1)
    return day


def _nyse_holidays(year: int) -> set[pd.Timestamp]:
    new_year = pd.Timestamp(year=year, month=1, day=1)
    if new_year.day_of_week == SUNDAY:
        new_year = new_year + pd.Timedelta(days=1)
    easter = pd.Timestamp(year=year, month=1, day=1) + pd.offsets.Easter()
    may_end = pd.Timestamp(year=year, month=5, day=31)

    holidays = {
        new_year,  # a Saturday date never matters: weekends are not sessions
        _nth_weekday(year, 1, MONDAY, 3),  # Martin Luther King Jr. Day
        _nth_weekday(year, 2, MONDAY, 3),  # Presidents' Day
        easter - pd.Timedelta(days=2),  # Good Friday
        may_end - pd.Timedelta(days=may_end.day_of_week),  # Memorial Day
        _nearest_workday(pd.Timestamp(year=year, month=7, day=4)),
        _nth_weekday(year, 9, MONDAY, 1),  # Labor Day
        _nth_weekday(year, 11, THURSDAY, 4),  # Thanksgiving
        _nearest_workday(pd.Timestamp(year=year, month=12, day=25)),
    }
    if year >= JUNETEENTH_FIRST_YEAR:
        holidays.add(_nearest_workday(pd.Timestamp(year=year, month=6, day=19)))
    return holidays


def _next_session(day: pd.Timestamp) -> pd.Timestamp:
    nxt = day + pd.Timedelta(days=1)
    while nxt.day_of_week >= SATURDAY or nxt in _nyse_holidays(nxt.year):
        nxt = nxt + pd.Timedelta(days=1)
    return nxt


class Strategy(BaseStrategy):
    universe = [
        "ZN=F", "ZB=F", "GC=F", "HG=F", "CL=F",
        "ZC=F", "ZS=F", "6E=F", "6J=F", "6A=F",
    ]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        s1 = _next_session(ctx.date.normalize())
        s2 = _next_session(s1)

        if s2.day_of_week == FRIDAY:
            target = WEIGHT
        elif s2.day_of_week == MONDAY:
            target = -WEIGHT
        else:
            target = 0.0

        close = prices.iloc[-1]
        return {
            t: (target if t in close.index and pd.notna(close[t]) else 0.0)
            for t in self.universe
        }
