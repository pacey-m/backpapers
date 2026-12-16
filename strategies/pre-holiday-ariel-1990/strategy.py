"""Pre-holiday effect: hold E-mini S&P 500 futures only on the session before each US market holiday.

Paper: Ariel, R. A. (1990), "High Stock Returns before Holidays: Existence and
Evidence on Possible Causes", Journal of Finance 45(5), 1611-1626.

Rules (meta.json "rules"):
1. NYSE full-day holidays are computed from their rules: New Year's Day,
   Martin Luther King Jr. Day, Presidents' Day, Good Friday, Memorial Day,
   Juneteenth (from 2022), Independence Day, Labor Day, Thanksgiving and
   Christmas; a holiday on a Sunday is observed on Monday, on a Saturday on
   Friday (except New Year's Day, which is then not observed). One-off closures
   (2018-12-05, 2025-01-09) are listed by date.
2. The pre-holiday session is the last trading day before a holiday.
3. Two sessions before it, target 100% of NAV long the E-mini S&P 500 future
   (ES=F); the trade fills at the next session's settlement.
4. On the session before the pre-holiday session, target 0; that fills at the
   pre-holiday session's settlement, so the position earns exactly the
   pre-holiday session, close to close.
5. Every other day: flat. Margin is idle cash, which earns nothing.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SPECIAL_CLOSURES = ["2018-12-05", "2025-01-09"]   # national days of mourning
DAY = pd.Timedelta(days=1)


def _easter(year: int) -> pd.Timestamp:
    """Gregorian Easter Sunday (anonymous Gregorian algorithm)."""
    a, b, c = year % 19, year // 100, year % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = (h + l - 7 * m + 114) % 31 + 1
    return pd.Timestamp(year, month, day)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    """n-th given weekday (0 = Monday) of a month; n = -1 for the last one."""
    if n > 0:
        first = pd.Timestamp(year, month, 1)
        return first + DAY * ((weekday - first.weekday()) % 7 + 7 * (n - 1))
    last = pd.Timestamp(year, month, 1) + pd.offsets.MonthEnd(0)
    return last - DAY * ((last.weekday() - weekday) % 7)


def _observed(day: pd.Timestamp) -> pd.Timestamp:
    if day.weekday() == 5:
        return day - DAY
    if day.weekday() == 6:
        return day + DAY
    return day


def nyse_holidays(first_year: int, last_year: int) -> list[str]:
    """NYSE full-day holidays between two years, as ISO dates."""
    out: list[pd.Timestamp] = []
    for y in range(first_year, last_year + 1):
        new_year = pd.Timestamp(y, 1, 1)
        if new_year.weekday() != 5:
            out.append(_observed(new_year))
        out += [_nth_weekday(y, 1, 0, 3), _nth_weekday(y, 2, 0, 3), _easter(y) - 2 * DAY,
                _nth_weekday(y, 5, 0, -1), _observed(pd.Timestamp(y, 7, 4)), _nth_weekday(y, 9, 0, 1),
                _nth_weekday(y, 11, 3, 4), _observed(pd.Timestamp(y, 12, 25))]
        if y >= 2022:
            out.append(_observed(pd.Timestamp(y, 6, 19)))
    return sorted({d.strftime("%Y-%m-%d") for d in out} | set(SPECIAL_CLOSURES))


HOLIDAYS = np.array(nyse_holidays(2014, 2035), dtype="datetime64[D]")


class Strategy(BaseStrategy):
    universe = ["ES=F"]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        d = np.datetime64(prices.index[-1].date(), "D")
        holiday = HOLIDAYS[HOLIDAYS > d]
        if len(holiday) == 0:
            return {"ES=F": 0.0}
        pre = np.busday_offset(holiday[0], 0, roll="backward", holidays=HOLIDAYS)   # last session before it
        # trading sessions strictly between d and the pre-holiday session
        between = int(np.busday_count(d + np.timedelta64(1, "D"), pre, holidays=HOLIDAYS))
        return {"ES=F": 1.0 if between == 1 else 0.0}
