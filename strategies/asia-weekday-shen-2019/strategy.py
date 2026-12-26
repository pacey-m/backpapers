"""Asian equity weekday effect: long Friday, short Monday.

Paper: Shen, X., Tsui, A. K. C. and Zhang, Z. (2019), "Volatility Timing in CPF
Investment Funds in Singapore: Do They Outperform Non-CPF Funds?", Risks 7(4),
106. doi:10.3390/risks7040106. The paper only reports the sign of the Monday and
Friday effects; the trading rule is a construction of meta.json.

Rules (meta.json "rules"):
1. The basket is EWJ, AAXJ, MCHI, EWH and EWT in equal weights: 20% of NAV each,
   so gross exposure is 100% when a position is on.
2. Decide every session t at the close. An order decided at t fills at the close
   of the next session, so it earns the return of the second session after t.
   Call that second session s.
3. Find s from the NYSE holiday calendar, which is known in advance: skip
   weekends, New Year's Day (the following Monday if it falls on a Sunday; not
   observed if it falls on a Saturday), Martin Luther King Jr. Day (third Monday
   of January), Presidents' Day (third Monday of February), Good Friday, Memorial
   Day (last Monday of May), Juneteenth (19 June, from 2022), Independence Day
   (4 July), Labor Day (first Monday of September), Thanksgiving (fourth Thursday
   of November) and Christmas (25 December). Juneteenth, Independence Day and
   Christmas are observed on the Friday before if they fall on a Saturday and on
   the Monday after if they fall on a Sunday.
4. If s is a Friday, set each ETF's target weight to +20% (long the basket over
   the Friday return).
5. If s is a Monday, set each ETF's target weight to -20% (short the basket over
   the Monday return, measured from the previous session's close).
6. Otherwise set every weight to zero.
7. In a normal week this means: the Wednesday decision goes long (filled at
   Thursday's close), the Thursday decision reverses to short (filled at Friday's
   close), the Friday decision closes the position (filled at Monday's close),
   and Monday and Tuesday decisions stay flat.
8. If a Friday or Monday is a market holiday, there is no position for that
   missing weekday. The strategy is expected to be in cash about 60% of sessions.

Implementation notes
* s is the second NYSE session strictly after the decision date. It is computed
  from the holiday rules above, never from price data.
* Good Friday is two days before Easter Sunday (Gregorian Easter algorithm).
* Unscheduled exchange closures are not anticipated.
* Flat days return explicit zero weights so that open positions are closed.
* An ETF with no price on the decision date gets weight 0; the others keep 20%.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.20
SESSIONS_AHEAD = 2
JUNETEENTH_FIRST_YEAR = 2022
MONDAY = 0
THURSDAY = 3
FRIDAY = 4
SATURDAY = 5
SUNDAY = 6


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def _observed(holiday: pd.Timestamp) -> pd.Timestamp:
    if holiday.day_of_week == SATURDAY:
        return holiday - pd.Timedelta(days=1)
    if holiday.day_of_week == SUNDAY:
        return holiday + pd.Timedelta(days=1)
    return holiday


def _easter_sunday(year: int) -> pd.Timestamp:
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
    return pd.Timestamp(year=year, month=month, day=day + 1)


def _holidays(year: int) -> set[pd.Timestamp]:
    may_end = pd.Timestamp(year=year, month=5, day=31)
    days = {
        _nth_weekday(year, 1, MONDAY, 3),
        _nth_weekday(year, 2, MONDAY, 3),
        _easter_sunday(year) - pd.Timedelta(days=2),
        may_end - pd.Timedelta(days=(may_end.day_of_week - MONDAY) % 7),
        _observed(pd.Timestamp(year=year, month=7, day=4)),
        _nth_weekday(year, 9, MONDAY, 1),
        _nth_weekday(year, 11, THURSDAY, 4),
        _observed(pd.Timestamp(year=year, month=12, day=25)),
    }
    new_year = pd.Timestamp(year=year, month=1, day=1)
    if new_year.day_of_week != SATURDAY:
        days.add(_observed(new_year))
    if year >= JUNETEENTH_FIRST_YEAR:
        days.add(_observed(pd.Timestamp(year=year, month=6, day=19)))
    return days


def _session_after(date: pd.Timestamp, count: int) -> pd.Timestamp:
    day = date.normalize()
    found = 0
    while found < count:
        day = day + pd.Timedelta(days=1)
        if day.day_of_week < SATURDAY and day not in _holidays(day.year):
            found += 1
    return day


class Strategy(BaseStrategy):
    universe = ["EWJ", "AAXJ", "MCHI", "EWH", "EWT"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weekday = _session_after(ctx.date, SESSIONS_AHEAD).day_of_week
        if weekday == FRIDAY:
            target = SLICE
        elif weekday == MONDAY:
            target = -SLICE
        else:
            target = 0.0
        close = prices.iloc[-1]
        return {t: (target if pd.notna(close[t]) else 0.0) for t in self.universe}
