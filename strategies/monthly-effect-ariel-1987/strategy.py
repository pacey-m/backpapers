"""Monthly effect: stocks only in the first half of the trading month.

Paper: Ariel, R. A. (1987), "A monthly effect in stock returns", Journal of
Financial Economics 18(1), 161-174. doi:10.1016/0304-405x(87)90066-3

Rules (meta.json "rules"):
1. The traded instrument is SPY. The position is either 100% of NAV long SPY or
   100% cash. There is no short position and no leverage.
2. A session's position in its month is counted on the NYSE trading calendar:
   day 1 is the first session of the calendar month, and the last session is the
   final session of that month.
3. The holding window of each month turn is nine sessions: the last session of a
   month plus sessions 1 to 8 of the following month. SPY should earn the
   close-to-close return of exactly these nine sessions.
4. Because an order decided at the close of session t is filled at the close of
   session t+1, the target weight set on date t is 1.0 if session t+2 (two NYSE
   sessions after t) is in the holding window, and 0.0 otherwise.
5. In practice the purchase is filled at the close of the second-to-last session
   of the month, and the sale is filled at the close of session 8 of the next
   month.
6. Future session dates are taken from the known NYSE holiday schedule (weekends
   and exchange holidays excluded), never from future price data.
7. The strategy is expected to be in cash for about 12 of every 21 sessions,
   roughly 55-60% of the time. Cash earns nothing.

Implementation notes
* The NYSE calendar is built from the holiday rules: New Year's Day (moved to
  Monday if on a Sunday, not observed on Friday if on a Saturday), Martin Luther
  King Day, Presidents' Day, Good Friday, Memorial Day, Juneteenth (from 2022),
  Independence Day, Labor Day, Thanksgiving and Christmas, plus the special
  closures of 2018-12-05 and 2025-01-09. Half-day sessions count as sessions.
* Ordinals are counted on that calendar, not on the price history.
* Rule 7 describes the expected outcome and adds no trading condition.
* The 0 or 1 target is returned on every decision date. No price history is used.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FIRST_SESSIONS = 8
LEAD_SESSIONS = 2
JUNETEENTH_FROM = 2022
SPECIAL_CLOSURES = ["2018-12-05", "2025-01-09"]


def _easter(year: int) -> pd.Timestamp:
    """Easter Sunday in the Gregorian calendar."""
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


def _nth_monday_or_day(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    """The n-th given weekday (Monday = 0) of a month."""
    first = pd.Timestamp(year=year, month=month, day=1)
    shift = (weekday - first.day_of_week) % 7 + 7 * (n - 1)
    return first + pd.Timedelta(days=shift)


def _observed(day: pd.Timestamp) -> pd.Timestamp:
    """Saturday holidays move to Friday, Sunday holidays to Monday."""
    if day.day_of_week == 5:
        return day - pd.Timedelta(days=1)
    if day.day_of_week == 6:
        return day + pd.Timedelta(days=1)
    return day


def _holidays(year: int) -> list[pd.Timestamp]:
    new_year = pd.Timestamp(year=year, month=1, day=1)
    if new_year.day_of_week == 6:
        new_year = new_year + pd.Timedelta(days=1)

    may_end = pd.Timestamp(year=year, month=5, day=31)
    memorial_day = may_end - pd.Timedelta(days=may_end.day_of_week)

    days = [
        new_year,
        _nth_monday_or_day(year, 1, 0, 3),   # Martin Luther King Day
        _nth_monday_or_day(year, 2, 0, 3),   # Presidents' Day
        _easter(year) - pd.Timedelta(days=2),  # Good Friday
        memorial_day,
        _observed(pd.Timestamp(year=year, month=7, day=4)),
        _nth_monday_or_day(year, 9, 0, 1),   # Labor Day
        _nth_monday_or_day(year, 11, 3, 4),  # Thanksgiving
        _observed(pd.Timestamp(year=year, month=12, day=25)),
    ]
    if year >= JUNETEENTH_FROM:
        days.append(_observed(pd.Timestamp(year=year, month=6, day=19)))
    return days


def _sessions(start: pd.Timestamp, end: pd.Timestamp) -> pd.DatetimeIndex:
    """NYSE sessions from start to end, both included."""
    days = pd.date_range(start, end, freq="D")
    closed = [pd.Timestamp(d) for d in SPECIAL_CLOSURES]
    for year in range(start.year, end.year + 1):
        closed.extend(_holidays(year))
    return days[(days.day_of_week < 5) & ~days.isin(closed)]


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        date = ctx.date.normalize()
        # Whole months: the decision month and the next one.
        start = date.replace(day=1)
        end = start + pd.DateOffset(months=2) - pd.Timedelta(days=1)
        sessions = _sessions(start, end)

        target = sessions[sessions > date][LEAD_SESSIONS - 1]
        month = sessions[(sessions.year == target.year) & (sessions.month == target.month)]
        ordinal = int((month <= target).sum())
        in_window = ordinal <= FIRST_SESSIONS or target == month[-1]
        return {"SPY": 1.0 if in_window else 0.0}
