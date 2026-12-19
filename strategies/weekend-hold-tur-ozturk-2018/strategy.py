"""Turkey weekend hold (Friday close to Monday close) on TUR.

Paper: Ozturk, M. B., Uysal, M., Arslan, H. and Kayhan, T. (2018), "The Impact
of Calendar Anomalies on Stock Return and Volatility: Evidence from Turkish
Stock Market", Omer Halisdemir Universitesi IIBF Dergisi 11(1), 221-238.
doi:10.25287/ohuiibf.381031

Rules (meta.json "rules"):
1. Run daily on the NYSE calendar. Trades execute at the next session's close.
2. Goal: own TUR from the close of the last session of each week (normally
   Friday) to the close of the first session of the following week (normally
   Monday).
3. On the second-to-last session of each calendar week (normally Thursday), set
   the target weight of TUR to +1.0. This fills at the last session's close.
4. On every other session, including the last session of the week (normally
   Friday), set the target weight to 0. The Friday decision therefore sells at
   Monday's close.
5. If a holiday shortens the week, use the last and second-to-last NYSE sessions
   of that week instead of Friday and Thursday.
6. Never short. The rest of the capital stays in cash earning nothing.
7. Expected to be in the market about 20% of sessions, so out of the market
   about 80% of the time.

Implementation notes
* "Second-to-last session of the week" needs the upcoming NYSE sessions, which
  are not in ``prices``. The NYSE holiday schedule is published in advance, so
  it is rebuilt here from the exchange's standing rules (New Year's Day, MLK
  Day, Presidents' Day, Good Friday, Memorial Day, Juneteenth from 2022,
  Independence Day, Labor Day, Thanksgiving, Christmas, with the NYSE weekend
  observance rules; a Saturday New Year's Day is not observed) plus the
  announced special closures 2018-12-05 and 2025-01-09. Unscheduled closures
  (e.g. weather) cannot be known in advance and are not modelled.
* Weeks are ISO calendar weeks (Monday to Sunday). Date t is the second-to-last
  session of its week when the next session is in the same week and the session
  after that is not. A week with a single session has no second-to-last
  session, so nothing is entered that week.
* Every decision returns an explicit target (1.0 on the entry day, 0.0
  otherwise); a 0.0 target while flat trades nothing.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "TUR"
WEIGHT = 1.0
SPECIAL_CLOSURES = frozenset(
    {pd.Timestamp(2018, 12, 5), pd.Timestamp(2025, 1, 9)}
)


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
    return pd.Timestamp(year, month, 1 + offset + 7 * (n - 1))


def _last_monday(year: int, month: int) -> pd.Timestamp:
    last = pd.Timestamp(year, month, 1) + pd.offsets.MonthEnd(0)
    return last - pd.Timedelta(days=int(last.day_of_week) % 7)


def _observed(day: pd.Timestamp) -> pd.Timestamp:
    if day.day_of_week == 5:
        return day - pd.Timedelta(days=1)
    if day.day_of_week == 6:
        return day + pd.Timedelta(days=1)
    return day


def _holidays(year: int) -> set[pd.Timestamp]:
    days = set()
    new_year = pd.Timestamp(year, 1, 1)
    if new_year.day_of_week == 6:
        days.add(new_year + pd.Timedelta(days=1))
    elif new_year.day_of_week < 5:
        days.add(new_year)
    days.add(_nth_weekday(year, 1, 0, 3))   # Martin Luther King Jr. Day
    days.add(_nth_weekday(year, 2, 0, 3))   # Washington's Birthday
    days.add(_easter(year) - pd.Timedelta(days=2))  # Good Friday
    days.add(_last_monday(year, 5))         # Memorial Day
    if year >= 2022:
        days.add(_observed(pd.Timestamp(year, 6, 19)))  # Juneteenth
    days.add(_observed(pd.Timestamp(year, 7, 4)))       # Independence Day
    days.add(_nth_weekday(year, 9, 0, 1))   # Labor Day
    days.add(_nth_weekday(year, 11, 3, 4))  # Thanksgiving
    days.add(_observed(pd.Timestamp(year, 12, 25)))     # Christmas
    return days


def _is_session(day: pd.Timestamp) -> bool:
    if day.day_of_week >= 5 or day in SPECIAL_CLOSURES:
        return False
    return day not in _holidays(day.year)


def _next_session(day: pd.Timestamp) -> pd.Timestamp:
    nxt = day + pd.Timedelta(days=1)
    while not _is_session(nxt):
        nxt = nxt + pd.Timedelta(days=1)
    return nxt


def _iso_week(day: pd.Timestamp) -> tuple[int, int]:
    iso = day.isocalendar()
    return (int(iso[0]), int(iso[1]))


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        today = pd.Timestamp(ctx.date.year, ctx.date.month, ctx.date.day)
        if ctx.is_week_end:
            return {TICKER: 0.0}
        week = _iso_week(today)
        nxt = _next_session(today)
        after = _next_session(nxt)
        second_to_last = _iso_week(nxt) == week and _iso_week(after) != week
        return {TICKER: WEIGHT if second_to_last else 0.0}
