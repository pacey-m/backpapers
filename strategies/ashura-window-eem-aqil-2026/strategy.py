"""Ashura window long in emerging markets (EEM).

Paper: Aqil, M., Ali, M. A. and Memon, I. A. (2026), "Impact of Islamic Calendar
Anomalies on Stock Return: A Comparative Study of Selected Countries
(2000-2026)", Insights (Bhalwal) International Journal of Humanities Management
and Social Sciences 3(8). doi:10.68156/qypqaf33

Rules (meta.json "rules"):
1. Calendar: each Islamic year's Ashura window runs from 1 Muharram to 10
   Muharram inclusive (ten calendar days), dated as in Pakistan, taken as the
   Umm al-Qura date plus one day (our choice of a fixed offset). 1 Muharram
   falls on 2017-09-22, 2018-09-12, 2019-09-01, 2020-08-21, 2021-08-10,
   2022-07-31, 2023-07-20, 2024-07-08, 2025-06-27, 2026-06-17, 2027-06-07,
   2028-05-26, 2029-05-15, 2030-05-05, 2031-04-24 and 2032-04-12 (our dates).
2. Hold EEM long at 100% of NAV for the daily returns of every NYSE session dated
   inside the window. Because orders fill at the next session's close, the target
   on decision date d is +1.0 if the second NYSE session after d lies inside a
   window (our choice of execution timing). The position is therefore bought at
   the close of the last session before the window and sold at the close of the
   last session inside it.
3. On every other decision date the target is 0 and the capital stays in cash.

Implementation notes
* A window is [start, start + 9 calendar days].
* After 2032 (Islamic year 1455 onward) the start dates come from the tabular
  civil Islamic calendar: Julian day number of 1 Muharram of year H is
  1948440 + 354*(H-1) + floor((3 + 11*H)/30).
* The second NYSE session after d is found from the calendar alone: weekdays
  that are not scheduled NYSE holidays (computed by rule). Unscheduled closures
  cannot be known in advance and are ignored.
* An explicit weight is returned on every decision date. Prices are not used
  for the signal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LISTED_STARTS = (
    "2017-09-22", "2018-09-12", "2019-09-01", "2020-08-21",
    "2021-08-10", "2022-07-31", "2023-07-20", "2024-07-08",
    "2025-06-27", "2026-06-17", "2027-06-07", "2028-05-26",
    "2029-05-15", "2030-05-05", "2031-04-24", "2032-04-12",
)
FIRST_TABULAR_YEAR = 1455  # Islamic year following the last listed date
WINDOW_DAYS = 10
SESSIONS_AHEAD = 2
JUNETEENTH_FIRST_YEAR = 2022


def _tabular_start(hijri_year: int) -> pd.Timestamp:
    """1 Muharram of ``hijri_year`` in the tabular civil Islamic calendar."""
    julian_day = 1948440 + 354 * (hijri_year - 1) + (3 + 11 * hijri_year) // 30
    # Julian day number 2451545 is 2000-01-01.
    return pd.Timestamp("2000-01-01") + pd.Timedelta(days=julian_day - 2451545)


def _in_window(day: pd.Timestamp) -> bool:
    length = pd.Timedelta(days=WINDOW_DAYS - 1)
    for text in LISTED_STARTS:
        start = pd.Timestamp(text)
        if start <= day <= start + length:
            return True
    hijri_year = FIRST_TABULAR_YEAR
    start = _tabular_start(hijri_year)
    while start <= day:
        if day <= start + length:
            return True
        hijri_year += 1
        start = _tabular_start(hijri_year)
    return False


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    """The n-th given weekday (Monday = 0) of a month."""
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.day_of_week) % 7 + 7 * (n - 1)
    return first + pd.Timedelta(days=offset)


def _easter(year: int) -> pd.Timestamp:
    """Gregorian Easter Sunday (Meeus/Jones/Butcher)."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    weekday_term = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * weekday_term) // 451
    month, day = divmod(h + weekday_term - 7 * m + 114, 31)
    return pd.Timestamp(year=year, month=month, day=day + 1)


def _observed(holiday: pd.Timestamp) -> pd.Timestamp:
    """Saturday holidays move to Friday, Sunday holidays to Monday."""
    if holiday.day_of_week == 5:
        return holiday - pd.Timedelta(days=1)
    if holiday.day_of_week == 6:
        return holiday + pd.Timedelta(days=1)
    return holiday


def _holidays(year: int) -> set[pd.Timestamp]:
    """Scheduled NYSE full-day holidays of ``year``."""
    new_year = pd.Timestamp(year=year, month=1, day=1)
    may_end = pd.Timestamp(year=year, month=5, day=31)
    days = {
        _nth_weekday(year, 1, 0, 3),                               # Martin Luther King Day
        _nth_weekday(year, 2, 0, 3),                               # Presidents' Day
        _easter(year) - pd.Timedelta(days=2),                      # Good Friday
        may_end - pd.Timedelta(days=may_end.day_of_week),          # Memorial Day
        _observed(pd.Timestamp(year=year, month=7, day=4)),        # Independence Day
        _nth_weekday(year, 9, 0, 1),                               # Labor Day
        _nth_weekday(year, 11, 3, 4),                              # Thanksgiving
        _observed(pd.Timestamp(year=year, month=12, day=25)),      # Christmas
    }
    # A Saturday New Year's Day is not observed on the Friday before.
    if new_year.day_of_week != 5:
        days.add(_observed(new_year))
    if year >= JUNETEENTH_FIRST_YEAR:
        days.add(_observed(pd.Timestamp(year=year, month=6, day=19)))
    return days


def _is_session(day: pd.Timestamp) -> bool:
    return day.day_of_week < 5 and day not in _holidays(day.year)


def _session_after(date: pd.Timestamp, count: int) -> pd.Timestamp:
    """The ``count``-th scheduled NYSE session after ``date``."""
    day = date
    found = 0
    while found < count:
        day = day + pd.Timedelta(days=1)
        if _is_session(day):
            found += 1
    return day


class Strategy(BaseStrategy):
    universe = ["EEM"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target_session = _session_after(ctx.date.normalize(), SESSIONS_AHEAD)
        return {"EEM": 1.0 if _in_window(target_session) else 0.0}
