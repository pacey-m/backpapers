"""First-quarter effect in South African equities (EZA).

Paper: Lobão, J. (2018), "Are African Stock Markets Inefficient? New Evidence on
Seasonal Anomalies", Scientific Annals of Economics and Business 65(3), 283-301.
doi:10.2478/saeb-2018-0023

Rules (meta.json "rules"):
1. Trade one instrument, EZA, as the proxy for the South African stock index.
   The weight is either 1.0 or 0.
2. The holding season is the first calendar quarter: the strategy should earn the
   daily close-to-close returns of every session dated in January, February or
   March.
3. Hold nothing on sessions dated April to December, leaving the capital in cash
   (our choice). The strategy is therefore out of the market about three
   quarters of the time.
4. Decide daily. Because an order fills at the next session's close, the target on
   decision date d is 1.0 if the second NYSE session after d falls in January,
   February or March, and 0 otherwise (our choice of timing). This buys at the
   close of the last session of December and sells at the close of the last
   session of March.

Implementation notes
* The second NYSE session after d is found from the published calendar, not from
  prices: step forward over calendar days, skipping weekends and the holidays
  that can move a quarter boundary (Christmas, New Year's Day and Good Friday,
  with their NYSE observance rules). Other holidays cannot change the answer.
* The target weight is returned on every decision date.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EZA"
HOLDING_MONTHS = (1, 2, 3)
SESSIONS_AHEAD = 2
SATURDAY = 5
SUNDAY = 6


def easter_sunday(year: int) -> pd.Timestamp:
    """Gregorian Easter Sunday (anonymous algorithm)."""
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
    return pd.Timestamp(year=year, month=month, day=day + 1)


def is_session(day: pd.Timestamp) -> bool:
    """NYSE session test, covering the closures that matter at quarter boundaries."""
    weekday = day.day_of_week
    if weekday >= SATURDAY:
        return False
    # Christmas: observed on 24 December (Friday) or 26 December (Monday).
    if day.month == 12:
        if day.day == 25:
            return False
        if day.day == 24 and weekday == 4:
            return False
        if day.day == 26 and weekday == 0:
            return False
    # New Year: observed on Monday 2 January, never on 31 December.
    if day.month == 1:
        if day.day == 1:
            return False
        if day.day == 2 and weekday == 0:
            return False
    good_friday = easter_sunday(day.year) - pd.Timedelta(days=2)
    return day != good_friday


def session_after(date: pd.Timestamp, count: int) -> pd.Timestamp:
    """The ``count``-th NYSE session after ``date``."""
    day = date.normalize()
    found = 0
    while found < count:
        day = day + pd.Timedelta(days=1)
        if is_session(day):
            found += 1
    return day


class Strategy(BaseStrategy):
    universe = ["EZA"]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target_session = session_after(ctx.date, SESSIONS_AHEAD)
        return {TICKER: 1.0 if target_session.month in HOLDING_MONTHS else 0.0}
