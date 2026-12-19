"""Weekend (Monday) effect short on an African equity ETF.

Paper: Kuria, A. M. and Riro, G. K. (2013), "Stock Market Anomalies: A Study of
Seasonal Effects on Average Returns of Nairobi Securities Exchange", Research
Journal of Finance and Accounting.

Rules (meta.json "rules"):
1. Decide each day at the close. Trades fill at the next session's close.
2. On the decision at the second-to-last session of each week (normally
   Thursday; Wednesday if Friday is a holiday), set the EZA weight to -1.0. The
   short is then established at the last session's close (normally Friday).
3. On the decision at the last session of the week (normally Friday), set the
   weight to 0. The short is closed at the next session's close, normally
   Monday, so the position earns the negative of the Friday-close-to-Monday-close
   return.
4. On all other days hold cash (weight 0).
5. The position is short about 1 of 5 sessions, so the strategy is in cash
   about 80% of the time.

Implementation notes
* The context only says whether t is the last session of its week, not whether
  it is the second-to-last. Because the NYSE schedule is published in advance,
  the strategy computes the regular NYSE full-day holidays itself. These are New
  Year's Day, MLK Day, Presidents' Day, Good Friday, Memorial Day, Juneteenth
  (from 2022), Independence Day, Labor Day, Thanksgiving and Christmas, with the
  usual Saturday-to-Friday and Sunday-to-Monday observance. NYSE does not close
  on Dec 31 when Jan 1 is a Saturday.
* t is the second-to-last session of its week when exactly one weekday session
  remains after t in the same Monday-Friday week. This also covers a Thursday
  holiday such as Thanksgiving: the short is then set on Wednesday and opened at
  Friday's close.
* Unscheduled closures (for example national days of mourning) are not in the
  computed calendar. In such a week the timing can be off by a session.
* The target weight is returned every day, as the extraction notes say. Sending
  0 while already flat trades nothing and costs nothing.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EZA"
SHORT_WEIGHT = -1.0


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
    return pd.Timestamp(year=year, month=month, day=day)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def _last_weekday(year: int, month: int, weekday: int) -> pd.Timestamp:
    last = pd.Timestamp(year=year, month=month, day=1) + pd.offsets.MonthEnd(0)
    offset = (last.day_of_week - weekday) % 7
    return last - pd.Timedelta(days=offset)


def _observed(day: pd.Timestamp, allow_friday_before: bool = True) -> pd.Timestamp | None:
    if day.day_of_week == 5:  # Saturday
        return day - pd.Timedelta(days=1) if allow_friday_before else None
    if day.day_of_week == 6:  # Sunday
        return day + pd.Timedelta(days=1)
    return day


def _nyse_holidays(year: int) -> set[pd.Timestamp]:
    days: list[pd.Timestamp | None] = [
        _observed(pd.Timestamp(year=year, month=1, day=1), allow_friday_before=False),
        _nth_weekday(year, 1, 0, 3),               # MLK Day
        _nth_weekday(year, 2, 0, 3),               # Presidents' Day
        _easter(year) - pd.Timedelta(days=2),      # Good Friday
        _last_weekday(year, 5, 0),                 # Memorial Day
        _observed(pd.Timestamp(year=year, month=7, day=4)),
        _nth_weekday(year, 9, 0, 1),               # Labor Day
        _nth_weekday(year, 11, 3, 4),              # Thanksgiving
        _observed(pd.Timestamp(year=year, month=12, day=25)),
    ]
    if year >= 2022:
        days.append(_observed(pd.Timestamp(year=year, month=6, day=19)))
    return {d.normalize() for d in days if d is not None}


def _sessions_left_in_week(date: pd.Timestamp) -> int:
    day = date.normalize()
    holidays = _nyse_holidays(day.year) | _nyse_holidays(day.year + 1)
    count = 0
    for k in range(1, 5 - day.day_of_week):
        d = day + pd.Timedelta(days=k)
        if d not in holidays:
            count += 1
    return count


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.is_week_end:
            return {TICKER: 0.0}
        if _sessions_left_in_week(ctx.date) == 1:
            return {TICKER: SHORT_WEIGHT}
        return {TICKER: 0.0}
