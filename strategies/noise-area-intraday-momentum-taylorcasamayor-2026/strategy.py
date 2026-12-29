"""Noise-band intraday momentum on gold, silver and oil ETFs.

Paper: Taylor-Casamayor (2026), "Do Popular Day-Trading Strategies Work",
Zenodo. doi:10.5281/zenodo.25508780

Rules (meta.json "rules"):
1. Trade GLD, SLV and USO independently of each other. Each open position has a
   weight of +1/3 (long) or -1/3 (short) of NAV, and a flat ETF has weight 0.
2. Use 5-minute bars of the regular session. Entry decisions are made every half
   hour from 10:00 to 15:30 US Eastern, inclusive. Stops and targets are also
   checked every 5 minutes from 10:05 to 15:55.
3. For each ETF and entry time t, compute the move from the open on each of the
   previous 20 sessions (today excluded): the absolute value of (price at time t
   / that session's 09:30 opening price - 1). Average the 20 values and multiply
   by 1.5 to get the band width w.
4. The upper line is max(today's opening price, previous session's closing
   price) x (1 + w). The lower line is min(today's opening price, previous
   session's closing price) x (1 - w).
5. At an entry time, if the ETF is flat, go long when the latest price is above
   the upper line and go short when it is below the lower line. While a position
   is open, further signals in either direction are ignored.
6. Allow at most 4 entries per ETF per day. After a position is closed, a new
   one may be opened only at a later entry time and only within this limit.
7. Each position has a fixed stop 0.17% from its entry price and a target 1.5
   times as far (0.255%) on the profitable side. At each check, close the
   position if the high or low of any 5-minute bar completed since entry has
   reached the stop or the target.
8. Close every open position at the decision one minute before the close, so
   that it fills at the 16:00 close. No position is held overnight and no new
   position is opened after 15:30.

Implementation notes
* The price at time t is the close of the 5-minute bar ending at t. A session's
  opening price is the open of its 09:30 bar (the bar ending 09:35). The previous
  close is the last bar close of the prior session.
* A past session without the needed bars (for example a half day) is skipped, so
  the average uses the most recent 20 sessions that have them. An ETF is not
  traded until 20 such sessions exist.
* Stops and targets use the engine's entry price and only bars that start at or
  after the entry fill. They are not resting orders.
* Entry count (rule 6): no state may be kept and closed trades are not visible,
  so the day's earlier trades are replayed from the 5-minute bars. The replay
  takes the open of the bar starting at the entry time as the fill price (the
  engine fills one minute later). The count can therefore differ from the actual
  trades when a stop or target is touched only marginally. The current position
  always comes from ctx.holdings.
* The "close-1" decision is the only one whose minute is not a multiple of 5.
* On scheduled early-close sessions (3 July, 24 December, the Friday after
  Thanksgiving) no position is opened from 13:00 on, so none is held overnight.
  A position found open from an earlier day is closed at once.
* lookback = 1800 bars (about 23 full sessions) covers the 20 past sessions,
  including up to two half days, plus the current session.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SLEEVE = 1.0 / 3.0
BAND_SESSIONS = 20
BAND_MULT = 1.5
STOP = 0.0017
TARGET = 1.5 * STOP
MAX_ENTRIES = 4

BAR_MIN = 5
SESSION_OPEN = 9 * 60 + 30
SLOTS = 78  # 5-minute bars in a full session; slot 0 ends at 09:35
EARLY_CLOSE = 13 * 60
ENTRY_MINUTES = list(range(10 * 60, 15 * 60 + 30 + 1, 30))
CHECK_MINUTES = list(range(10 * 60, 15 * 60 + 55 + 1, BAR_MIN))
DECISION_TIMES = [f"{m // 60:02d}:{m % 60:02d}" for m in CHECK_MINUTES] + ["close-1"]


def _slot(minute: int) -> int:
    """Grid column of the bar ending at ``minute`` (minutes after midnight)."""
    return (minute - SESSION_OPEN) // BAR_MIN - 1


def _grid(values: np.ndarray, days: np.ndarray, slots: np.ndarray, n_days: int) -> np.ndarray:
    """Arrange bar values as a (session, time of day) array."""
    out = np.full((n_days, SLOTS), np.nan)
    valid = (slots >= 0) & (slots < SLOTS)
    out[days[valid], slots[valid]] = values[valid]
    return out


def _is_early_close(day: pd.Timestamp) -> bool:
    if (day.month, day.day) in ((7, 3), (12, 24)):
        return True
    return day.month == 11 and day.day_of_week == 4 and 23 <= day.day <= 29


def _signal(opens: np.ndarray, closes: np.ndarray, slot: int) -> int:
    """+1 / -1 / 0 at the bar ``slot`` of the latest session (rules 3 to 5)."""
    if len(closes) < 2:
        return 0
    price = closes[-1, slot]
    today_open = opens[-1, 0]
    previous = closes[-2][np.isfinite(closes[-2])]
    if not np.isfinite(price) or not np.isfinite(today_open) or previous.size == 0:
        return 0
    moves = np.abs(closes[:-1, slot] / opens[:-1, 0] - 1.0)
    moves = moves[np.isfinite(moves)]
    if moves.size < BAND_SESSIONS:
        return 0
    width = BAND_MULT * float(moves[-BAND_SESSIONS:].mean())
    if price > max(today_open, previous[-1]) * (1.0 + width):
        return 1
    if price < min(today_open, previous[-1]) * (1.0 - width):
        return -1
    return 0


def _touched(side: int, entry: float, highs: np.ndarray, lows: np.ndarray) -> np.ndarray:
    """Bars whose range reached the stop or the target (rule 7)."""
    if side > 0:
        return (lows <= entry * (1.0 - STOP)) | (highs >= entry * (1.0 + TARGET))
    return (highs >= entry * (1.0 + STOP)) | (lows <= entry * (1.0 - TARGET))


def _entries_so_far(
    opens: np.ndarray, highs: np.ndarray, lows: np.ndarray, closes: np.ndarray, minute_now: int
) -> int:
    """Replay the latest session's trades at entry times before ``minute_now``."""
    count = 0
    closed_at = 0  # check time at which the last replayed position was closed
    last_slot = _slot(minute_now)
    for minute in ENTRY_MINUTES:
        if minute >= minute_now or count >= MAX_ENTRIES:
            break
        if minute <= closed_at:
            continue
        slot = _slot(minute)
        side = _signal(opens, closes, slot)
        if side == 0:
            continue
        count += 1
        entry = opens[-1, slot + 1]
        if not np.isfinite(entry):
            entry = closes[-1, slot]
        first = slot + 2  # first bar starting after the fill
        hits = np.flatnonzero(
            _touched(side, entry, highs[-1, first:last_slot + 1], lows[-1, first:last_slot + 1])
        )
        if hits.size == 0:
            break
        closed_at = SESSION_OPEN + BAR_MIN * (first + int(hits[0]) + 1)
    return count


class Strategy(BaseStrategy):
    universe = ["GLD", "SLV", "USO"]
    rebalance = "I"
    decision_times = DECISION_TIMES
    bar = "5Min"
    fields = ["open", "high", "low", "close"]
    lookback = 1800

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        minute_now = ctx.time.hour * 60 + ctx.time.minute
        held = [t for t in self.universe if ctx.holdings.get(t, 0.0) != 0.0]
        orders: dict[str, float | None] = {t: None for t in self.universe}

        # Rule 8: one minute before the close, flatten everything.
        if minute_now % BAR_MIN != 0:
            if not held:
                return None
            for ticker in held:
                orders[ticker] = 0.0
            return orders

        early_over = minute_now >= EARLY_CLOSE and _is_early_close(ctx.time)
        entry_time = minute_now in ENTRY_MINUTES and not early_over
        if not held and not entry_time:
            return None

        index = prices.index
        if index[-1].date() != ctx.time.date():
            return None
        days, sessions = pd.factorize(index.normalize())
        minutes = np.asarray(index.hour * 60 + index.minute)
        slots = (minutes - SESSION_OPEN) // BAR_MIN - 1
        n_days = len(sessions)
        now_slot = _slot(minute_now)

        for ticker in self.universe:
            if ticker not in held and not entry_time:
                continue
            opens, highs, lows, closes = (
                _grid(prices[field][ticker].to_numpy(dtype=float), days, slots, n_days)
                for field in self.fields
            )

            if ticker in held:
                # Rule 7: stop or target on bars starting at or after the fill.
                entered = ctx.entry_date[ticker]
                if entered.date() != ctx.time.date():
                    orders[ticker] = 0.0
                    continue
                entry_minute = entered.hour * 60 + entered.minute
                first = (entry_minute - SESSION_OPEN + BAR_MIN - 1) // BAR_MIN
                side = 1 if ctx.holdings[ticker] > 0 else -1
                hit = _touched(
                    side,
                    ctx.entry_price[ticker],
                    highs[-1, first:now_slot + 1],
                    lows[-1, first:now_slot + 1],
                )
                if hit.any():
                    orders[ticker] = 0.0
                continue

            # Rules 5 and 6: a flat ETF at an entry time.
            side = _signal(opens, closes, now_slot)
            if side == 0:
                continue
            if _entries_so_far(opens, highs, lows, closes, minute_now) >= MAX_ENTRIES:
                continue
            orders[ticker] = side * SLEEVE

        if all(weight is None for weight in orders.values()):
            return None
        return orders
