"""Weekend reversal of Friday's bitcoin move in ether.

Paper: Zhang, H. (2026), "Options Flow in Spot Crypto ETFs Does Not Predict the
Weekend: A Pre-Specified Null, a Contrarian Lead, and a Frozen Forward Test",
arXiv:2612.02319.

Rules (meta.json "rules"):
1. Use 60-minute bars for BTC-USD and ETH-USD. Decision times are "20:00" and
   "21:00" UTC every day; on all days other than Friday and Sunday the strategy
   returns no change.
2. Determine the UTC time of 16:00 New York time with a hard-coded US
   daylight-saving rule. Daylight time runs from the second Sunday of March to
   the first Sunday of November. During daylight time the Friday decision time
   is 20:00 UTC, otherwise 21:00 UTC. Compute this from the calendar date only,
   without any timezone library.
3. Entry, every Friday at the decision time that matches 16:00 New York time:
   compute BTC-USD's return from the close of the 60-minute bar ending at the
   same UTC clock time on Thursday (24 hours earlier) to the close of the bar
   ending at the Friday decision time.
4. If that BTC return is positive, set the ETH-USD weight to -1.0 (short 100% of
   NAV). If it is negative, set the ETH-USD weight to +1.0 (long 100% of NAV).
   If it is exactly zero or either price is missing, hold nothing that weekend.
   BTC-USD always has weight 0.
5. Exit: on Sunday, at the same UTC decision time as the Friday entry (exactly
   48 hours later), set all weights to 0.
6. Trade every Friday of the calendar, including Fridays that are US market
   holidays. The rest of the capital stays in uninvested cash, and the strategy
   is flat from Sunday's exit until the next Friday's entry.

Implementation notes
* Daylight time: the second Sunday of March is the first Sunday on or after
  March 8; the first Sunday of November is the first Sunday on or after
  November 1. A Friday on or after the March Sunday and before the November
  Sunday is in daylight time (entry 20:00 UTC); all other Fridays use 21:00 UTC.
  Only naive calendar dates are used, no timezone library.
* The Sunday exit hour is computed from the Friday two days earlier (Sunday's
  date minus 2 days), so it always equals that weekend's entry hour even on the
  Sunday the clocks change; the exit is exactly 48 hours after the entry.
* Prices are the closes of the 60-minute bars ending exactly at the Friday
  decision time and 24 hours earlier (bars are indexed by their end time). If
  either bar is missing or NaN, the weekend is skipped (all weights 0).
* A position still open at a Friday (e.g. a missed Sunday exit) is closed at
  the Friday 20:00 decision when the entry is at 21:00; when the entry is at
  20:00, the new entry weights simply replace it. Monday to Thursday always
  return "no change", as rule 1 says.
* lookback = 48 hourly bars (two days), enough for the 24-hour BTC return.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "BTC-USD"
TRADED = "ETH-USD"
POSITION = 1.0
DST_HOUR = 20       # 16:00 New York in daylight time, UTC
STANDARD_HOUR = 21  # 16:00 New York in standard time, UTC
FRIDAY = 4
SUNDAY = 6
FLAT = {SIGNAL: 0.0, TRADED: 0.0}


def _first_sunday_on_or_after(year: int, month: int, day: int) -> pd.Timestamp:
    d = pd.Timestamp(year=year, month=month, day=day)
    return d + pd.Timedelta(days=(6 - d.day_of_week) % 7)


def _entry_hour(friday: pd.Timestamp) -> int:
    """UTC hour of 16:00 New York time on this (naive) calendar date."""
    start = _first_sunday_on_or_after(friday.year, 3, 8)
    end = _first_sunday_on_or_after(friday.year, 11, 1)
    return DST_HOUR if start <= friday < end else STANDARD_HOUR


def _bar_close(series: pd.Series, when: pd.Timestamp) -> float | None:
    if when not in series.index:
        return None
    value = series.loc[when]
    if isinstance(value, pd.Series):
        value = value.iloc[-1]
    value = float(value)
    if value != value or value <= 0.0:
        return None
    return value


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD"]
    rebalance = "I"
    decision_times = ["20:00", "21:00"]
    bar = "60Min"
    lookback = 48

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        now = ctx.time
        if now is None:
            return None
        day = pd.Timestamp(year=now.year, month=now.month, day=now.day)
        weekday = day.day_of_week
        holding = abs(float(ctx.holdings.get(TRADED, 0.0))) > 0.0

        if weekday == SUNDAY:
            exit_hour = _entry_hour(day - pd.Timedelta(days=2))
            if now.hour == exit_hour and holding:
                return dict(FLAT)
            return None

        if weekday != FRIDAY:
            return None

        entry_hour = _entry_hour(day)
        if now.hour < entry_hour:
            # Stale position from a missed exit: close it before the entry.
            return dict(FLAT) if holding else None
        if now.hour != entry_hour:
            return None

        btc = prices[SIGNAL]
        p_now = _bar_close(btc, now)
        p_prev = _bar_close(btc, now - pd.Timedelta(hours=24))
        if p_now is None or p_prev is None:
            return dict(FLAT)
        ret = p_now / p_prev - 1.0
        if ret > 0.0:
            return {SIGNAL: 0.0, TRADED: -POSITION}
        if ret < 0.0:
            return {SIGNAL: 0.0, TRADED: POSITION}
        return dict(FLAT)
