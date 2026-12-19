"""Friday (weekend effect) long in Indonesian equities.

Paper: Jannah, R. and Hidayat, N. K. (2024), "Market Anomalies: January Effect
and Weekend Effect on Stock Return", Jurnal Ilmu Keuangan dan Perbankan (JIKA)
13(2). doi:10.34010/jika.v13i2.12783

Rules (meta.json "rules"):
1. Decisions are made daily on every session close.
2. Entry: on the close of the Wednesday session (or the session two before the
   Friday session when a holiday shifts the week), set the target weight of
   EIDO to +1.0. The trade fills at Thursday's close, so the position captures
   Friday's close-to-close return.
3. Exit: on Thursday's decision (the session before the Friday session), set
   the target weight to 0. The trade fills at Friday's close.
4. On every other day (Friday, Monday, Tuesday) the target weight is 0, so the
   strategy holds cash.
5. If a Friday is a market holiday, treat the last session of that week as the
   'Friday' session.
6. The strategy is invested about one session in five and is out of the market
   about 80% of the time.
7. No shorting and no leverage. Cash earns nothing.

Implementation notes
* The "Friday" session is the last NYSE session of the decision date's
  calendar week (Monday-Friday). The strategy counts the sessions left in the
  week after the decision date t: 2 left -> target +1.0 (entry), anything else
  -> target 0 (exit on 1 left, cash otherwise). ``ctx.is_week_end`` marks the
  week's last session itself.
* Future sessions of the week are found from the published NYSE holiday rules
  (New Year, MLK, Presidents, Good Friday, Memorial, Juneteenth from 2022,
  Independence, Labor, Thanksgiving, Christmas, with weekend observance).
  Unscheduled closures (e.g. national days of mourning) cannot be known in
  advance and are not anticipated.
* Simplest reading for very short weeks: the entry/exit sessions are looked
  for within the same calendar week only; a week with fewer than three sessions
  has no entry.
* Prices are not used; the rule is purely calendar-based.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EIDO"
LONG_WEIGHT = 1.0
ENTRY_SESSIONS_LEFT = 2


def _easter(year: int) -> pd.Timestamp:
    """Gregorian Easter Sunday (anonymous Gregorian algorithm)."""
    a = year % 19
    b = year // 100
    c = year % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    ell = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * ell) // 451
    month = (h + ell - 7 * m + 114) // 31
    day = (h + ell - 7 * m + 114) % 31 + 1
    return pd.Timestamp(year, month, day)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year, month, 1)
    offset = (weekday - first.day_of_week) % 7 + 7 * (n - 1)
    return first + pd.Timedelta(days=offset)


def _last_weekday(year: int, month: int, weekday: int) -> pd.Timestamp:
    last = pd.Timestamp(year, month, 1) + pd.offsets.MonthEnd(0)
    return last - pd.Timedelta(days=(last.day_of_week - weekday) % 7)


def _observed(day: pd.Timestamp) -> pd.Timestamp:
    if day.day_of_week == 5:
        return day - pd.Timedelta(days=1)
    if day.day_of_week == 6:
        return day + pd.Timedelta(days=1)
    return day


def _nyse_holidays(year: int) -> set[pd.Timestamp]:
    days = set()
    new_year = pd.Timestamp(year, 1, 1)
    if new_year.day_of_week == 6:
        days.add(new_year + pd.Timedelta(days=1))
    elif new_year.day_of_week < 5:
        days.add(new_year)
    days.add(_nth_weekday(year, 1, 0, 3))                 # MLK Day
    days.add(_nth_weekday(year, 2, 0, 3))                 # Presidents Day
    days.add(_easter(year) - pd.Timedelta(days=2))        # Good Friday
    days.add(_last_weekday(year, 5, 0))                   # Memorial Day
    if year >= 2022:
        days.add(_observed(pd.Timestamp(year, 6, 19)))    # Juneteenth
    days.add(_observed(pd.Timestamp(year, 7, 4)))         # Independence Day
    days.add(_nth_weekday(year, 9, 0, 1))                 # Labor Day
    days.add(_nth_weekday(year, 11, 3, 4))                # Thanksgiving
    days.add(_observed(pd.Timestamp(year, 12, 25)))       # Christmas
    return days


def _sessions_left_in_week(date: pd.Timestamp) -> int:
    """Scheduled NYSE sessions after ``date`` up to Friday of the same week."""
    friday = date + pd.Timedelta(days=4 - date.day_of_week)
    holidays = _nyse_holidays(date.year) | _nyse_holidays(friday.year)
    left = 0
    for n in range(1, 5 - date.day_of_week):
        day = date + pd.Timedelta(days=n)
        if day not in holidays:
            left += 1
    return left


class Strategy(BaseStrategy):
    universe = ["EIDO"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        date = pd.Timestamp(ctx.date).normalize()
        left = 0 if ctx.is_week_end else _sessions_left_in_week(date)
        weight = LONG_WEIGHT if left == ENTRY_SESSIONS_LEFT else 0.0
        return {TICKER: float(weight)}
