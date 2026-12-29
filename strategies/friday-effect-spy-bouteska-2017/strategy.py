"""Friday effect from the Tunisian stock market, traded on an Africa equity proxy (AFK).

Paper: Bouteska, A. and Regaieg, B. (2017), "Financial market anomalies:
evidence from Tunisia stock market", Asian Journal of Empirical Research 7(9),
238-250. doi:10.18488/journal.1007/2017.7.9/1007.9.238.250

Rules (meta.json "rules"):
1. Trade a single instrument, AFK, as a proxy for the Tunisian stock index. The
   position is either 100% of NAV long or entirely cash, never short.
2. Hold AFK only for the Friday session's return, measured from the close of the
   previous session to Friday's close. Stay in cash for all other sessions, so
   the strategy is out of the market about 80% of the time (long-only, one day a
   week: our choice of how to trade the Friday result).
3. Decide every day (D). On decision date t, find the second NYSE session after
   t using the exchange's holiday calendar known in advance. Set the target
   weight to 1.0 if that session is a Friday and to 0.0 otherwise. Because orders
   fill at the next session's close, this buys at the close before Friday and
   sells at Friday's close (our choice of implementation).
4. In a week where Friday is an exchange holiday, take no position. Where
   Thursday is a holiday, the purchase is made at Wednesday's close and the
   position is still sold at Friday's close (our choice).

Implementation notes
* NYSE sessions are weekdays that are not holidays. Holidays are computed from
  the date alone, never from the price index: New Year's Day (Monday 2 Jan if
  1 Jan is a Sunday; no closure if it is a Saturday), Martin Luther King Day,
  Washington's Birthday, Good Friday, Memorial Day, Juneteenth (from 2022),
  Independence Day, Labor Day, Thanksgiving and Christmas. Juneteenth,
  Independence Day and Christmas move to Friday if on a Saturday and to Monday
  if on a Sunday.
* The one-off closures 2018-12-05 and 2025-01-09 are also treated as holidays.
* Rule 4 follows directly from rule 3 once holidays are skipped.
* An explicit weight is returned every day. No price history is needed, so
  lookback is 1.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "AFK"
LONG_WEIGHT = 1.0
SESSIONS_AHEAD = 2
MONDAY = 0
THURSDAY = 3
FRIDAY = 4
SATURDAY = 5
SUNDAY = 6
JUNETEENTH_FIRST_YEAR = 2022
ONE_OFF_CLOSURES = ("2018-12-05", "2025-01-09")


def _date(year: int, month: int, day: int) -> pd.Timestamp:
    return pd.Timestamp(year=year, month=month, day=day)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = _date(year, month, 1)
    offset = (weekday - first.day_of_week) % 7 + 7 * (n - 1)
    return first + pd.Timedelta(days=offset)


def _observed(holiday: pd.Timestamp) -> pd.Timestamp:
    """Saturday holidays move to Friday, Sunday holidays to Monday."""
    if holiday.day_of_week == SATURDAY:
        return holiday - pd.Timedelta(days=1)
    if holiday.day_of_week == SUNDAY:
        return holiday + pd.Timedelta(days=1)
    return holiday


def _easter_sunday(year: int) -> pd.Timestamp:
    """Gregorian computus."""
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
    return _date(year, month, day + 1)


def _holidays(year: int) -> set[pd.Timestamp]:
    new_year = _date(year, 1, 1)
    if new_year.day_of_week == SUNDAY:
        new_year = new_year + pd.Timedelta(days=1)
    may_end = _date(year, 5, 31)
    memorial_day = may_end - pd.Timedelta(days=(may_end.day_of_week - MONDAY) % 7)

    holidays = {
        new_year,
        _nth_weekday(year, 1, MONDAY, 3),             # Martin Luther King Day
        _nth_weekday(year, 2, MONDAY, 3),             # Washington's Birthday
        _easter_sunday(year) - pd.Timedelta(days=2),  # Good Friday
        memorial_day,
        _observed(_date(year, 7, 4)),                 # Independence Day
        _nth_weekday(year, 9, MONDAY, 1),             # Labor Day
        _nth_weekday(year, 11, THURSDAY, 4),          # Thanksgiving
        _observed(_date(year, 12, 25)),               # Christmas
    }
    if year >= JUNETEENTH_FIRST_YEAR:
        holidays.add(_observed(_date(year, 6, 19)))
    holidays.update(pd.Timestamp(d) for d in ONE_OFF_CLOSURES)
    return holidays


def _is_session(day: pd.Timestamp) -> bool:
    return day.day_of_week < SATURDAY and day not in _holidays(day.year)


def _session_after(date: pd.Timestamp, count: int) -> pd.Timestamp:
    """The ``count``-th NYSE session after ``date``."""
    day = date.normalize()
    found = 0
    while found < count:
        day = day + pd.Timedelta(days=1)
        if _is_session(day):
            found += 1
    return day


class Strategy(BaseStrategy):
    universe = ["AFK"]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        held_session = _session_after(ctx.date, SESSIONS_AHEAD)
        is_friday = held_session.day_of_week == FRIDAY
        return {TICKER: LONG_WEIGHT if is_friday else 0.0}
