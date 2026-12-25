"""Monday hold in US equity index futures (reverse weekend effect).

Paper: Brusa, J., Hernandez, R. and Liu, P. (2011), "Reverse weekend effect,
trading volume, and illiquidity", Managerial Finance.
doi:10.1108/03074351111153212

Rules (meta.json "rules"):
1. Universe: ES=F, NQ=F, RTY=F, YM=F, each with a 25% weight when invested
   (total gross 1.0). Rebalance daily.
2. On each decision date, check whether the next NYSE session is the last
   session before a weekend (the session after it is more than 1 calendar day
   later). The 'Friday' is the last session of the calendar week, so it moves
   earlier if Friday is a holiday.
3. If it is (usually Thursday), target +0.25 in each of the four futures. The
   order fills at the next close, which is the Friday close.
4. On every other decision date, including the Friday decision, target 0 in
   all four. The Friday decision therefore sells at the following Monday close.
5. Result: long from Friday close to Monday close, flat otherwise. The strategy
   is in the market about 20% of the time.

Implementation notes
* ``prices`` only reaches back in time, so the next two NYSE sessions after the
  decision date are computed from the published NYSE holiday rules (New Year's
  Day, Martin Luther King Jr. Day, Washington's Birthday, Good Friday, Memorial
  Day, Juneteenth from 2022, Independence Day, Labor Day, Thanksgiving,
  Christmas, with NYSE's weekend observance rules) plus the announced special
  closures (2018-12-05, 2025-01-09). The schedule is published in advance, so
  this is not look-ahead. A future unscheduled closure is not known here.
* Ambiguity: rule 2 is applied literally. The test is "the session after the
  next session is more than 1 calendar day after it". This covers weekends and
  also midweek holiday gaps, as the extraction notes say. A long-weekend gap
  such as a Monday holiday is covered by the same test.
* Flat days return 0 in every future. That causes no trade when nothing is held.
* ``prices`` is not used for the signal. A small lookback is enough.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WEIGHT = 0.25
SPECIAL_CLOSURES = {pd.Timestamp("2018-12-05"), pd.Timestamp("2025-01-09")}


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year, month, 1)
    offset = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def _last_weekday(year: int, month: int, weekday: int) -> pd.Timestamp:
    last = pd.Timestamp(year, month + 1, 1) - pd.Timedelta(days=1)
    return last - pd.Timedelta(days=(last.day_of_week - weekday) % 7)


def _observed(day: pd.Timestamp) -> pd.Timestamp:
    if day.day_of_week == 5:
        return day - pd.Timedelta(days=1)
    if day.day_of_week == 6:
        return day + pd.Timedelta(days=1)
    return day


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


def _nyse_holidays(year: int) -> set[pd.Timestamp]:
    days = set()
    new_year = pd.Timestamp(year, 1, 1)
    if new_year.day_of_week == 6:
        days.add(new_year + pd.Timedelta(days=1))
    elif new_year.day_of_week < 5:
        days.add(new_year)
    days.add(_nth_weekday(year, 1, 0, 3))            # Martin Luther King Jr. Day
    days.add(_nth_weekday(year, 2, 0, 3))            # Washington's Birthday
    days.add(_easter(year) - pd.Timedelta(days=2))   # Good Friday
    days.add(_last_weekday(year, 5, 0))              # Memorial Day
    if year >= 2022:
        days.add(_observed(pd.Timestamp(year, 6, 19)))  # Juneteenth
    days.add(_observed(pd.Timestamp(year, 7, 4)))    # Independence Day
    days.add(_nth_weekday(year, 9, 0, 1))            # Labor Day
    days.add(_nth_weekday(year, 11, 3, 4))           # Thanksgiving
    days.add(_observed(pd.Timestamp(year, 12, 25)))  # Christmas
    days.update(d for d in SPECIAL_CLOSURES if d.year == year)
    return days


def _is_session(day: pd.Timestamp) -> bool:
    return day.day_of_week < 5 and day not in _nyse_holidays(day.year)


def _next_session(day: pd.Timestamp) -> pd.Timestamp:
    nxt = day + pd.Timedelta(days=1)
    while not _is_session(nxt):
        nxt = nxt + pd.Timedelta(days=1)
    return nxt


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "RTY=F", "YM=F"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        today = pd.Timestamp(ctx.date).normalize()
        s1 = _next_session(today)
        s2 = _next_session(s1)
        long_next = (s2 - s1).days > 1
        w = WEIGHT if long_next else 0.0
        return {t: float(w) for t in self.universe}
