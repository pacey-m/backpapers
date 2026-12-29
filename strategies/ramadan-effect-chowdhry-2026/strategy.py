"""Ramadan effect in Turkey, Malaysia and Indonesia equities.

Paper: Chowdhry, M. A. (2026), "Did the Ramadan Effect Survive Its Own
Discovery? Out-of-Sample Evidence from Turkey, Malaysia, Indonesia and the
United States, 1990-2026", SSRN. doi:10.2139/ssrn.7706198

Rules (meta.json "rules"):
1. Trade three equity markets, Turkey (TUR), Malaysia (EWM) and Indonesia
   (EIDO). No other instrument is traded, and there is no price-based signal or
   filter.
2. Ramadan dates follow the Umm al-Qura calendar. For each year, S is the first
   day of Ramadan and L is its last day, the day before Eid al-Fitr. The dates
   are fixed in advance in a table.
3. Entry: buy at the close of the last trading session strictly before S.
   Because orders fill at the next session's close, the order is decided one
   session earlier, on the first decision date whose second following NYSE
   session falls between S and L inclusive.
4. Exit: sell everything at the close of the last trading session on or before
   L. The exit is decided one session earlier, on the first decision date whose
   second following NYSE session is after L.
5. At entry, give each of the three ETFs a weight of one third of NAV. Between
   entry and exit make no change, so the weights drift with prices.
6. Outside these windows the portfolio is entirely in cash, which is about 11
   months a year (more than 90% of sessions). The strategy is long only, with
   no leverage and no shorting.

Implementation notes
* The table holds (S, Eid al-Fitr) pairs for 2015-2035; L is Eid minus one
  calendar day. Outside the table the strategy stays in cash.
* Future NYSE sessions come from the calendar only: weekends and the scheduled
  NYSE holidays are skipped. Unscheduled closures are ignored.
* Entry fires when the second following session is inside a window and nothing
  is held. Exit fires when that session is outside every window and something
  is held. Every other decision returns None (no trade).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WEIGHT = 1.0 / 3.0
SESSIONS_AHEAD = 2
JUNETEENTH_FROM = 2022

# (first day of Ramadan, Eid al-Fitr), Umm al-Qura calendar.
RAMADAN_EID = (
    ("2015-06-18", "2015-07-17"),
    ("2016-06-06", "2016-07-06"),
    ("2017-05-27", "2017-06-25"),
    ("2018-05-16", "2018-06-15"),
    ("2019-05-06", "2019-06-04"),
    ("2020-04-24", "2020-05-24"),
    ("2021-04-13", "2021-05-13"),
    ("2022-04-02", "2022-05-02"),
    ("2023-03-23", "2023-04-21"),
    ("2024-03-11", "2024-04-10"),
    ("2025-03-01", "2025-03-30"),
    ("2026-02-18", "2026-03-20"),
    ("2027-02-08", "2027-03-09"),
    ("2028-01-28", "2028-02-26"),
    ("2029-01-16", "2029-02-14"),
    ("2030-01-05", "2030-02-04"),
    ("2030-12-26", "2031-01-24"),
    ("2031-12-15", "2032-01-14"),
    ("2032-12-04", "2033-01-02"),
    ("2033-11-23", "2033-12-23"),
    ("2034-11-12", "2034-12-12"),
    ("2035-11-01", "2035-12-01"),
)

# (S, L) with both ends inclusive.
WINDOWS = tuple(
    (pd.Timestamp(start), pd.Timestamp(eid) - pd.Timedelta(days=1))
    for start, eid in RAMADAN_EID
)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    """The n-th given weekday (Monday = 0) of a month."""
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def _observed(year: int, month: int, day: int) -> pd.Timestamp:
    """A fixed-date holiday: Saturday moves to Friday, Sunday to Monday."""
    holiday = pd.Timestamp(year=year, month=month, day=day)
    if holiday.day_of_week == 5:
        return holiday - pd.Timedelta(days=1)
    if holiday.day_of_week == 6:
        return holiday + pd.Timedelta(days=1)
    return holiday


def _easter(year: int) -> pd.Timestamp:
    """Easter Sunday (anonymous Gregorian algorithm)."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    offset = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * offset) // 451
    month, day = divmod(h + offset - 7 * m + 114, 31)
    return pd.Timestamp(year=year, month=month, day=day + 1)


def _nyse_holidays(year: int) -> set[pd.Timestamp]:
    """Scheduled NYSE holidays of one year."""
    new_year = pd.Timestamp(year=year, month=1, day=1)
    if new_year.day_of_week == 6:  # a Saturday New Year's Day is not moved
        new_year = new_year + pd.Timedelta(days=1)
    may_end = pd.Timestamp(year=year, month=5, day=31)
    holidays = {
        new_year,
        _nth_weekday(year, 1, 0, 3),  # Martin Luther King Day
        _nth_weekday(year, 2, 0, 3),  # Washington's Birthday
        _easter(year) - pd.Timedelta(days=2),  # Good Friday
        may_end - pd.Timedelta(days=may_end.day_of_week),  # Memorial Day
        _observed(year, 7, 4),  # Independence Day
        _nth_weekday(year, 9, 0, 1),  # Labor Day
        _nth_weekday(year, 11, 3, 4),  # Thanksgiving
        _observed(year, 12, 25),  # Christmas
    }
    if year >= JUNETEENTH_FROM:
        holidays.add(_observed(year, 6, 19))
    return holidays


def _session_after(date: pd.Timestamp, n: int) -> pd.Timestamp:
    """The n-th NYSE session after ``date``."""
    day = date.normalize()
    found = 0
    while found < n:
        day = day + pd.Timedelta(days=1)
        if day.day_of_week < 5 and day not in _nyse_holidays(day.year):
            found += 1
    return day


class Strategy(BaseStrategy):
    universe = ["TUR", "EWM", "EIDO"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target_session = _session_after(ctx.date, SESSIONS_AHEAD)
        in_window = any(start <= target_session <= last for start, last in WINDOWS)
        held = bool(ctx.holdings)

        if in_window and not held:
            return {t: WEIGHT for t in self.universe}
        if not in_window and held:
            return {t: 0.0 for t in self.universe}
        return None
