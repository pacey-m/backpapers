"""Nasdaq noise-band intraday momentum with a fixed stop and target (QQQ).

Paper: Taylor-Casamayor (2026), "Do Popular Day-Trading Strategies Work",
Zenodo. doi:10.5281/zenodo.25508780

Rules (meta.json "rules"):
1. Trade QQQ only, in the regular session, on 1-minute bars. The strategy is
   evaluated at every minute from 10:00 US Eastern to one minute before the
   close, and no position is ever held overnight.
2. For each entry check time T, measure the typical move: for each of the
   previous 20 sessions take |price at T / that session's opening price - 1|,
   and average the 20 values (today is excluded). The band width is 1.5 times
   this average. The price at T is the close of the 1-minute bar ending at T,
   and the opening price is the open of the 09:30 bar.
3. Upper line at T = max(today's open, previous session's close) x (1 + band
   width). Lower line at T = min(today's open, previous session's close) x
   (1 - band width).
4. Entry checks happen only every half hour from 10:00 to 15:30. If flat, go
   long when the price is above the upper line and short when it is below the
   lower line. Otherwise stay flat.
5. Each trade is a constant size of 100% of NAV (weight +1 long, -1 short). Only
   one position is open at a time, and entry signals are ignored while a
   position is open.
6. Every trade has a fixed stop 0.17% from the entry price against the position
   and a target 0.255% in its favour. At each minute, if the latest 1-minute
   bar's low or high has reached either level, set the weight to 0. After an
   exit, a new entry is allowed from the next half-hour check, including in the
   same direction.
7. No more than 4 entries are allowed per session.
8. Close any open position before the session ends: at one minute before the
   close, set the weight to 0 so that it fills at the close.

Implementation notes
* The entry price is the engine's fill price (one minute after the signal). The
  stop and target are tested only on bars after the fill bar. No new position is
  opened on the decision that closes one.
* The strategy keeps no state, so the number of entries made earlier in the
  session is found by replaying rules 2-6 over the session's bars, taking the
  close of the bar one minute after each signal as the fill price.
* Early closes (13:00) follow the standard NYSE calendar: the day after
  Thanksgiving, and 3 July and 24 December when they fall Monday to Thursday.
  On those days, check times at or after the close are skipped and the position
  is closed at 12:59.
* The average for time T uses the last 20 earlier sessions that were still open
  at T. A missing bar at T is replaced by the last bar before it. There is no
  trade until 20 such sessions are available. The oldest session in the window
  is not used, because the window may cut off its opening bars.
* The previous close is the last bar of the previous session. All prices are on
  the same adjusted basis.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "QQQ"
BAND_SESSIONS = 20
BAND_MULTIPLIER = 1.5
STOP = 0.0017
TARGET = 1.5 * STOP
MAX_ENTRIES = 4
SIZE = 1.0

FIRST_MINUTE = 10 * 60                                   # 10:00
CHECK_MINUTES = list(range(FIRST_MINUTE, 15 * 60 + 31, 30))  # 10:00, ..., 15:30
# Every minute from 10:00 to 15:58, then one minute before the close.
DECISION_TIMES = [f"{m // 60:02d}:{m % 60:02d}" for m in range(FIRST_MINUTE, 15 * 60 + 59)] + ["close-1"]


def _close_minute(day: pd.Timestamp) -> int:
    """Scheduled NYSE close of ``day``, in minutes after midnight."""
    after_thanksgiving = day.month == 11 and day.day_of_week == 4 and 23 <= day.day <= 29
    holiday_eve = (day.month, day.day) in ((7, 3), (12, 24)) and day.day_of_week <= 3
    return 13 * 60 if after_thanksgiving or holiday_eve else 16 * 60


def _exit_hit(side: int, entry: float, high: np.ndarray, low: np.ndarray) -> np.ndarray:
    """True where a bar has reached the stop or the target of a position."""
    stop = entry * (1.0 - side * STOP)
    target = entry * (1.0 + side * TARGET)
    if side > 0:
        return (low <= stop) | (high >= target)
    return (high >= stop) | (low <= target)


def _signal(
    check: int,
    days: pd.DatetimeIndex,
    starts: np.ndarray,
    minutes: np.ndarray,
    opens: np.ndarray,
    closes: np.ndarray,
) -> int:
    """+1 (above the upper line), -1 (below the lower line) or 0 at minute ``check``."""
    moves: list[float] = []
    # Earlier sessions, newest first; session 0 of the window may be incomplete.
    for k in range(len(starts) - 2, 0, -1):
        first, end = starts[k], starts[k + 1]
        if _close_minute(days[first]) < check:
            continue
        pos = first + np.searchsorted(minutes[first:end], check, side="right") - 1
        if pos < first:
            continue
        moves.append(abs(closes[pos] / opens[first] - 1.0))
        if len(moves) == BAND_SESSIONS:
            break
    if len(moves) < BAND_SESSIONS:
        return 0

    first = starts[-1]
    pos = first + np.searchsorted(minutes[first:], check, side="right") - 1
    if pos < first:
        return 0
    width = BAND_MULTIPLIER * float(np.mean(moves))
    previous_close = closes[first - 1]
    upper = max(opens[first], previous_close) * (1.0 + width)
    lower = min(opens[first], previous_close) * (1.0 - width)
    if closes[pos] > upper:
        return 1
    if closes[pos] < lower:
        return -1
    return 0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "I"
    decision_times = DECISION_TIMES
    bar = "1Min"
    fields = ["open", "high", "low", "close"]
    lookback = 9400  # today plus more than 20 earlier sessions of 1-minute bars

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        clock = ctx.time
        minute = clock.hour * 60 + clock.minute
        held = ctx.holdings.get(TICKER, 0.0)

        # Rule 8: flat from one minute before the close.
        if minute >= _close_minute(clock) - 1:
            return {TICKER: 0.0} if held else None

        # Rule 6: stop and target, on bars after the fill bar only.
        if held:
            if ctx.sessions_held(TICKER, prices) == 0:
                return None
            side = 1 if held > 0 else -1
            high = prices["high"][TICKER].iloc[-1]
            low = prices["low"][TICKER].iloc[-1]
            if _exit_hit(side, ctx.entry_price[TICKER], high, low):
                return {TICKER: 0.0}
            return None

        # Rule 4: entries at the half-hour checks only.
        if minute not in CHECK_MINUTES or prices.index[-1].date() != clock.date():
            return None

        index = prices.index
        days = index.normalize()
        starts = np.flatnonzero(np.concatenate(([True], days[1:] != days[:-1])))
        minutes = np.asarray(index.hour * 60 + index.minute)
        opens = prices["open"][TICKER].to_numpy(dtype=float)
        highs = prices["high"][TICKER].to_numpy(dtype=float)
        lows = prices["low"][TICKER].to_numpy(dtype=float)
        closes = prices["close"][TICKER].to_numpy(dtype=float)

        side = _signal(minute, days, starts, minutes, opens, closes)
        if side == 0:
            return None

        # Rule 7: count the entries made earlier in this session.
        first = starts[-1]
        entries = 0
        exit_minute = 0
        for check in CHECK_MINUTES:
            if check >= minute:
                break
            if check <= exit_minute:
                continue  # a position was still open at this check
            past_side = _signal(check, days, starts, minutes, opens, closes)
            if past_side == 0:
                continue
            entries += 1
            fill = first + np.searchsorted(minutes[first:], check + 1, side="left")
            if fill >= len(closes):
                break
            hit = _exit_hit(past_side, closes[fill], highs[fill + 1:], lows[fill + 1:])
            if not hit.any():
                break
            exit_minute = minutes[fill + 1 + int(np.argmax(hit))]

        if entries >= MAX_ENTRIES:
            return None
        return {TICKER: SIZE * side}
