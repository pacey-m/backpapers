"""Pre-holiday effect on the South Africa ETF (EZA).

Paper: Lobão, J. (2018), "Are African Stock Markets Inefficient? New Evidence
on Seasonal Anomalies", Scientific Annals of Economics and Business.
doi:10.2478/saeb-2018-0023

Rules (meta.json "rules"):
1. Decision dates are daily NYSE sessions. A holiday is a weekday NYSE closure
   (weekday that is not a session, excluding weekends) such as New Year, MLK,
   Presidents, Good Friday, Memorial, Juneteenth, Independence, Labor,
   Thanksgiving, Christmas.
2. On the last session before each NYSE holiday (the session immediately before
   a weekday closure, where the next calendar weekday is not a session), set
   the EZA target weight to +1.0.
3. The order executes at the next session's close, which is the close on the
   day of the holiday-eve decision plus one session, so the position is
   effectively held across the following session's return. On the next
   decision date, set the weight to 0 (cash).
4. On all other days hold 0 weight (cash, no interest). Expected to be invested
   only about 9 to 10 sessions per year, so it is in cash over 95% of the time.

Implementation notes
* ``prices`` ends at the decision date, so it cannot show whether the next
  weekday is a session. The NYSE holiday schedule is published in advance, so
  it is rebuilt here from NYSE's standing rules (no look-ahead): New Year's Day
  (Sunday -> Monday; Saturday -> no closure), MLK Day (3rd Monday of January),
  Presidents' Day (3rd Monday of February), Good Friday, Memorial Day (last
  Monday of May), Juneteenth (from 2022), Independence Day, Labor Day (1st
  Monday of September), Thanksgiving (4th Thursday of November) and Christmas
  (Saturday -> Friday, Sunday -> Monday for all but New Year's Day).
* As a second check, a session that is the last of its week (``ctx.is_week_end``)
  but not a Friday is also a holiday eve, which also catches special closures
  present in the engine's calendar (e.g. national days of mourning).
* Exit: on any non-eve decision while EZA is held, the target is 0. When no
  entry and no exit fire, return None (nothing traded).
* If an exit day is itself a holiday eve, the target stays +1.0.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EZA"
WEIGHT = 1.0


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year, month, 1)
    offset = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def _last_weekday(year: int, month: int, day: int, weekday: int) -> pd.Timestamp:
    last = pd.Timestamp(year, month, day)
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
    month, day = divmod(h + l - 7 * m + 114, 31)
    return pd.Timestamp(year, month, day + 1)


def _observed(d: pd.Timestamp) -> pd.Timestamp:
    if d.day_of_week == 5:
        return d - pd.Timedelta(days=1)
    if d.day_of_week == 6:
        return d + pd.Timedelta(days=1)
    return d


def _nyse_holidays(year: int) -> set[pd.Timestamp]:
    days: set[pd.Timestamp] = set()
    new_year = pd.Timestamp(year, 1, 1)
    if new_year.day_of_week == 6:
        days.add(new_year + pd.Timedelta(days=1))
    elif new_year.day_of_week != 5:
        days.add(new_year)
    days.add(_nth_weekday(year, 1, 0, 3))                 # MLK Day
    days.add(_nth_weekday(year, 2, 0, 3))                 # Presidents' Day
    days.add(_easter(year) - pd.Timedelta(days=2))        # Good Friday
    days.add(_last_weekday(year, 5, 31, 0))               # Memorial Day
    if year >= 2022:
        days.add(_observed(pd.Timestamp(year, 6, 19)))    # Juneteenth
    days.add(_observed(pd.Timestamp(year, 7, 4)))         # Independence Day
    days.add(_nth_weekday(year, 9, 0, 1))                 # Labor Day
    days.add(_nth_weekday(year, 11, 3, 4))                # Thanksgiving
    days.add(_observed(pd.Timestamp(year, 12, 25)))       # Christmas
    return days


def _is_holiday_eve(ctx: Context) -> bool:
    today = pd.Timestamp(ctx.date).normalize()
    if ctx.is_week_end and today.day_of_week < 4:
        return True
    nxt = today + pd.Timedelta(days=1)
    while nxt.day_of_week >= 5:
        nxt = nxt + pd.Timedelta(days=1)
    return nxt in _nyse_holidays(nxt.year)


class Strategy(BaseStrategy):
    universe = ["EZA"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if _is_holiday_eve(ctx):
            return {TICKER: WEIGHT}
        if ctx.holdings.get(TICKER, 0.0) != 0.0:
            return {TICKER: 0.0}
        return None
