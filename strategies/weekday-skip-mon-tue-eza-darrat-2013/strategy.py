"""South African day-of-the-week effect: buy into Monday-Tuesday weakness.

Paper: Darrat, A. F. (2013), "Seasonal Anomalies: A Closer Look at the
Johannesburg Stock Exchange", Contemporary Management Research 9(2), 155-168.
doi:10.7903/cmr.10629

Rules (meta.json "rules"):
1. Trade one instrument, EZA, as the proxy for the Johannesburg stock market.
   The position is either 100% of NAV long or 100% cash; there is no short
   position, leverage, volatility scaling or other filter.
2. Treat Monday and Tuesday as the buying days: own EZA only for the
   close-to-close returns of Wednesday, Thursday and Friday sessions, and be in
   cash for the returns of Monday and Tuesday sessions (about 40% of the time).
   Holding through Friday is our reading of the paper (our choice).
3. Decide every day. Because an order decided at the close of session t fills at
   the close of session t+1 and first earns the return of session t+2, set the
   target weight to 1.0 if session t+2 on the NYSE calendar is a Wednesday,
   Thursday or Friday, and to 0.0 if it is a Monday or Tuesday (our choice of
   timing). In a normal week this buys at Tuesday's close and sells at Friday's
   close; around holidays each session is classified by its own weekday.

Implementation notes
* Session t+2 comes from the calendar alone, never from prices: it is the second
  weekday after t that is not a scheduled NYSE holiday.
* Scheduled holidays are computed by rule: New Year's Day (a Sunday one moves to
  Monday, a Saturday one is not observed), Martin Luther King Day, Presidents'
  Day, Good Friday, Memorial Day, Juneteenth (from 2022), Independence Day,
  Labor Day, Thanksgiving and Christmas. For Juneteenth, July 4 and Christmas a
  Saturday holiday is observed on Friday and a Sunday one on Monday.
* Unscheduled closures are ignored.
* The target is returned on every decision date, including the first.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EZA"
SESSIONS_AHEAD = 2
HELD_WEEKDAYS = (2, 3, 4)  # Wednesday, Thursday, Friday (Monday = 0)
JUNETEENTH_FIRST_YEAR = 2022


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year=year, month=month, day=1)
    offset = (weekday - first.day_of_week) % 7 + 7 * (n - 1)
    return first + pd.Timedelta(days=offset)


def _easter_sunday(year: int) -> pd.Timestamp:
    """Gregorian computus."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    j = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * j) // 451
    month, day = divmod(h + j - 7 * m + 114, 31)
    return pd.Timestamp(year=year, month=month, day=day + 1)


def _observed(year: int, month: int, day: int) -> pd.Timestamp:
    """A Saturday holiday moves to Friday, a Sunday one to Monday."""
    date = pd.Timestamp(year=year, month=month, day=day)
    if date.day_of_week == 5:
        return date - pd.Timedelta(days=1)
    if date.day_of_week == 6:
        return date + pd.Timedelta(days=1)
    return date


def _holidays(year: int) -> set[tuple[int, int]]:
    """Scheduled NYSE holidays of ``year`` as (month, day) pairs."""
    may_end = pd.Timestamp(year=year, month=5, day=31)
    dates = [
        _nth_weekday(year, 1, 0, 3),                     # Martin Luther King Day
        _nth_weekday(year, 2, 0, 3),                     # Presidents' Day
        _easter_sunday(year) - pd.Timedelta(days=2),     # Good Friday
        may_end - pd.Timedelta(days=may_end.day_of_week),  # Memorial Day
        _observed(year, 7, 4),                           # Independence Day
        _nth_weekday(year, 9, 0, 1),                     # Labor Day
        _nth_weekday(year, 11, 3, 4),                    # Thanksgiving
        _observed(year, 12, 25),                         # Christmas
    ]
    if year >= JUNETEENTH_FIRST_YEAR:
        dates.append(_observed(year, 6, 19))

    new_year = pd.Timestamp(year=year, month=1, day=1)
    if new_year.day_of_week == 6:
        dates.append(new_year + pd.Timedelta(days=1))
    elif new_year.day_of_week < 5:
        dates.append(new_year)

    return {(date.month, date.day) for date in dates}


def _session_after(date: pd.Timestamp, count: int) -> pd.Timestamp:
    """The ``count``-th scheduled NYSE session after ``date``."""
    day = date
    found = 0
    while found < count:
        day = day + pd.Timedelta(days=1)
        if day.day_of_week < 5 and (day.month, day.day) not in _holidays(day.year):
            found += 1
    return day


class Strategy(BaseStrategy):
    universe = ["EZA"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target_session = _session_after(ctx.date, SESSIONS_AHEAD)
        return {TICKER: 1.0 if target_session.day_of_week in HELD_WEEKDAYS else 0.0}
