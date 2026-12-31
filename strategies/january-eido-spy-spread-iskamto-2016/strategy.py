"""Start-of-week effect in Indonesian equities (short EIDO over the first session).

Paper: Iskamto, D. (2016), "Anomaly Pasar Pada Bursa Efek Indonesia", Jurnal
Tepak Manajemen Bisnis 7(3), 388-398.

Rules (meta.json "rules"):
1. Trade one instrument, EIDO, as a proxy for the Indonesian LQ45 index, using
   daily close-to-close returns.
2. The start of the week is the first NYSE session of each calendar week (our
   choice: normally Monday, or Tuesday after a Monday holiday). All other
   sessions are outside the window.
3. Hold a weight of -1.0 (short 100% of NAV) over the start-of-week session,
   following the sign of the paper's negative early-week average. At all other
   times hold 0 (cash), so the strategy is out of the market about four sessions
   in five.
4. The short runs from the close of the last session of one week to the close of
   the first session of the next. Because orders fill at the next session's
   close, the decision to go short is made on the second-to-last session of the
   week and the decision to cover on the last session of the week (our choice of
   timing, from the known exchange calendar).

Implementation notes
* A weight decided on date d fills at the close of the next session s1 and earns
  the return from s1 to the session after it, s2. The target is -1.0 when s2 is in
  a later ISO week than s1 (s2 is then the first session of its week), else 0.0.
* s1 and s2 come from a deterministic NYSE holiday calendar, not from price rows.
  It covers the regular holidays (Juneteenth from 2022) and the special closures
  of 2018-12-05 and 2025-01-09.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EIDO"
SHORT_WEIGHT = -1.0
JUNETEENTH_FROM = 2022
SPECIAL_CLOSURES = ((2018, 12, 5), (2025, 1, 9))
MONDAY = 0
THURSDAY = 3
SATURDAY = 5
SUNDAY = 6


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> tuple[int, int]:
    """(month, day) of the n-th given weekday of a month."""
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.day_of_week) % 7
    return month, 1 + offset + 7 * (n - 1)


def _observed(year: int, month: int, day: int) -> tuple[int, int]:
    """(month, day) a fixed holiday is observed: Saturday -> Friday, Sunday -> Monday."""
    date = pd.Timestamp(year=year, month=month, day=day)
    if date.day_of_week == SATURDAY:
        date = date - pd.Timedelta(days=1)
    elif date.day_of_week == SUNDAY:
        date = date + pd.Timedelta(days=1)
    return date.month, date.day


def _good_friday(year: int) -> tuple[int, int]:
    """(month, day) of Good Friday (Gregorian Easter Sunday minus two days)."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    g = (b - (b + 8) // 25 + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    el = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * el) // 451
    month, day = divmod(h + el - 7 * m + 114, 31)
    friday = pd.Timestamp(year=year, month=month, day=day + 1) - pd.Timedelta(days=2)
    return friday.month, friday.day


def _holidays(year: int) -> set[tuple[int, int]]:
    """NYSE full-day closures of a year as (month, day) pairs."""
    may_end = pd.Timestamp(year=year, month=5, day=31)
    days = {
        _nth_weekday(year, 1, MONDAY, 3),     # Martin Luther King Jr. Day
        _nth_weekday(year, 2, MONDAY, 3),     # Presidents' Day
        _good_friday(year),
        (5, 31 - may_end.day_of_week),        # Memorial Day
        _observed(year, 7, 4),                # Independence Day
        _nth_weekday(year, 9, MONDAY, 1),     # Labor Day
        _nth_weekday(year, 11, THURSDAY, 4),  # Thanksgiving
        _observed(year, 12, 25),              # Christmas
    }
    # New Year's Day is not observed when it falls on a Saturday.
    new_year = pd.Timestamp(year=year, month=1, day=1).day_of_week
    if new_year == SUNDAY:
        days.add((1, 2))
    elif new_year != SATURDAY:
        days.add((1, 1))
    if year >= JUNETEENTH_FROM:
        days.add(_observed(year, 6, 19))
    days.update((month, day) for y, month, day in SPECIAL_CLOSURES if y == year)
    return days


def _next_session(date: pd.Timestamp) -> pd.Timestamp:
    """The first NYSE session after ``date``."""
    day = date + pd.Timedelta(days=1)
    while day.day_of_week >= SATURDAY or (day.month, day.day) in _holidays(day.year):
        day = day + pd.Timedelta(days=1)
    return day


class Strategy(BaseStrategy):
    universe = ["EIDO"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        fill = _next_session(ctx.date)
        held_to = _next_session(fill)
        starts_week = held_to.isocalendar()[:2] != fill.isocalendar()[:2]
        return {TICKER: SHORT_WEIGHT if starts_week else 0.0}
