"""Monday effect in Australian resource stocks (BHP and Rio Tinto).

Paper: Liu, B. and Li, B. (2010), "Day-of-the-week effects: another evidence from
top 50 Australian stocks", European Journal of Economics, Finance and
Administrative Sciences 24. http://hdl.handle.net/10072/35064

Rules (meta.json "rules"):
1. Trade the stocks that showed a significantly higher Monday return than on other
   weekdays and that have a long US listing: BHP and RIO, each with a 50% long
   weight when invested (equal weighting is our choice).
2. At the close of every NYSE session, work out the next two scheduled NYSE
   sessions. If the second of them is a Monday, set the target to 50% BHP and 50%
   RIO. Because orders fill at the next session's close, the position is bought at
   the last close before the weekend and earns the Monday close-to-close return.
3. On every other session set both targets to zero, so the position bought before
   the weekend is sold at Monday's close. If Monday is a market holiday, no
   position is taken that week, since there is no Monday return (our choice).
4. Never short and apply no filter or stop. All uninvested capital stays in cash,
   so the strategy is out of the market roughly 80% of the time.

Implementation notes
* The scheduled NYSE sessions are the weekdays that are not scheduled holidays.
  The holidays are computed from the calendar date alone (no future price dates):
  New Year's Day (a Sunday one moves to Monday, a Saturday one is not observed),
  Martin Luther King Day, Presidents' Day, Good Friday, Memorial Day, Juneteenth
  (from 2022), Independence Day, Labor Day, Thanksgiving and Christmas.
  Juneteenth, Independence Day and Christmas move from Saturday to Friday and
  from Sunday to Monday.
* Unscheduled closures are ignored.
* The signal depends only on the date, so explicit weights are returned on every
  call and the price history is not used.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.50
MONDAY = 0
THURSDAY = 3
SATURDAY = 5
SUNDAY = 6
JUNETEENTH_FIRST_YEAR = 2022


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.day_of_week) % 7 + 7 * (n - 1)
    return first + pd.Timedelta(days=offset)


def _nearest_workday(day: pd.Timestamp) -> pd.Timestamp:
    if day.day_of_week == SATURDAY:
        return day - pd.Timedelta(days=1)
    if day.day_of_week == SUNDAY:
        return day + pd.Timedelta(days=1)
    return day


def _nyse_holidays(year: int) -> set[pd.Timestamp]:
    new_year = pd.Timestamp(year=year, month=1, day=1)
    easter = new_year + pd.offsets.Easter()
    may_end = pd.Timestamp(year=year, month=5, day=31)

    holidays = {
        _nth_weekday(year, 1, MONDAY, 3),                   # Martin Luther King Day
        _nth_weekday(year, 2, MONDAY, 3),                   # Presidents' Day
        easter - pd.Timedelta(days=2),                      # Good Friday
        may_end - pd.Timedelta(days=may_end.day_of_week),   # Memorial Day
        _nearest_workday(pd.Timestamp(year=year, month=7, day=4)),
        _nth_weekday(year, 9, MONDAY, 1),                   # Labor Day
        _nth_weekday(year, 11, THURSDAY, 4),                # Thanksgiving
        _nearest_workday(pd.Timestamp(year=year, month=12, day=25)),
    }
    # New Year's Day: Sunday moves to Monday; Saturday is not observed.
    if new_year.day_of_week == SUNDAY:
        holidays.add(new_year + pd.Timedelta(days=1))
    elif new_year.day_of_week != SATURDAY:
        holidays.add(new_year)
    if year >= JUNETEENTH_FIRST_YEAR:
        holidays.add(_nearest_workday(pd.Timestamp(year=year, month=6, day=19)))
    return holidays


def _next_session(day: pd.Timestamp) -> pd.Timestamp:
    following = day + pd.Timedelta(days=1)
    while following.day_of_week >= SATURDAY or following in _nyse_holidays(following.year):
        following = following + pd.Timedelta(days=1)
    return following


class Strategy(BaseStrategy):
    universe = ["BHP", "RIO"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        second = _next_session(_next_session(ctx.date.normalize()))
        target = SLICE if second.day_of_week == MONDAY else 0.0
        return {ticker: target for ticker in self.universe}
