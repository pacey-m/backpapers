"""Turn of the month on the S&P 500 (last session plus first three).

Paper: Naresh Kumar Parveen Kumar (2026), "Backtest Validator: a test battery for
killing false positives in trading-signal research", Zenodo.
doi:10.5281/zenodo.25536055

Rules (meta.json "rules"):
1. The holding window of each month boundary is four NYSE sessions: the last
   session of a month and the first, second and third sessions of the following
   month. The position must earn the close-to-close return of exactly these four
   sessions, so it is bought at the close of the second-to-last session of the
   month and sold at the close of the third session of the next month.
2. Decide every day. Because an order fills at the next session's close, at the
   close of session t look up the second NYSE session after t in the exchange
   calendar (known in advance from the regular holiday schedule). The target is
   invested if that session is the last session of its month or one of the first
   three sessions of its month, and flat otherwise.
3. When invested, the weight in SPY is 100% of NAV; otherwise it is 0% and
   everything is in cash. There is no trend filter, stop or volatility scaling.
   The strategy is expected to be out of the market about 80% of the time.

Implementation notes
* The calendar is built from the regular NYSE holiday rules, because future rows
  are never in ``prices``. A holiday on a Saturday is observed on the Friday and
  one on a Sunday on the Monday, except that New Year's Day on a Saturday is not
  observed. Juneteenth counts from 2022. Half-days are normal sessions.
* Unscheduled closures (for example 2018-12-05 and 2025-01-09) are not in the
  calendar, neither ahead of time nor afterwards.
* ``None`` is returned when the position already matches the target, so there is
  no daily rebalancing.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SPY"
WEIGHT = 1.0
SESSIONS_AHEAD = 2
FIRST_SESSIONS = 3
JUNETEENTH_FROM = 2022
MONDAY = 0
THURSDAY = 3
SATURDAY = 5
SUNDAY = 6


def _date(year: int, month: int, day: int) -> pd.Timestamp:
    return pd.Timestamp(year=year, month=month, day=day)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = _date(year, month, 1)
    offset = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def _observed(holiday: pd.Timestamp) -> pd.Timestamp:
    if holiday.day_of_week == SATURDAY:
        return holiday - pd.Timedelta(days=1)
    if holiday.day_of_week == SUNDAY:
        return holiday + pd.Timedelta(days=1)
    return holiday


def _easter(year: int) -> pd.Timestamp:
    """Easter Sunday in the Gregorian calendar."""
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
    return _date(year, month, day + 1)


def _holidays(year: int) -> list[pd.Timestamp]:
    """Regular NYSE full-day holidays of ``year``."""
    may_end = _date(year, 5, 31)
    days = [
        _nth_weekday(year, 1, MONDAY, 3),                                 # Martin Luther King Jr. Day
        _nth_weekday(year, 2, MONDAY, 3),                                 # Presidents' Day
        _easter(year) - pd.Timedelta(days=2),                             # Good Friday
        may_end - pd.Timedelta(days=(may_end.day_of_week - MONDAY) % 7),  # Memorial Day
        _observed(_date(year, 7, 4)),                                     # Independence Day
        _nth_weekday(year, 9, MONDAY, 1),                                 # Labor Day
        _nth_weekday(year, 11, THURSDAY, 4),                              # Thanksgiving
        _observed(_date(year, 12, 25)),                                   # Christmas
    ]
    new_year = _date(year, 1, 1)
    if new_year.day_of_week != SATURDAY:
        days.append(_observed(new_year))
    if year >= JUNETEENTH_FROM:
        days.append(_observed(_date(year, 6, 19)))
    return days


def _in_window(date: pd.Timestamp) -> bool:
    """True if the second session after ``date`` is in a turn-of-month window."""
    start = _date(date.year, date.month, 1)
    end = start + pd.DateOffset(months=3)
    holidays = [day for year in range(start.year, end.year + 1) for day in _holidays(year)]
    weekdays = pd.bdate_range(start, end)
    sessions = weekdays[~weekdays.isin(holidays)]
    target = sessions[sessions > date][SESSIONS_AHEAD - 1]
    month = sessions[(sessions.year == target.year) & (sessions.month == target.month)]
    return bool(target == month[-1] or target in month[:FIRST_SESSIONS])


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        invest = _in_window(ctx.date.normalize())
        held = ctx.holdings.get(TICKER, 0.0) > 0.0
        if invest == held:
            return None
        return {TICKER: WEIGHT if invest else 0.0}
