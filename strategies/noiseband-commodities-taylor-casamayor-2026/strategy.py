"""Gold, silver and oil noise-band intraday momentum.

Paper: Taylor-Casamayor (2026), "Do Popular Day-Trading Strategies Work",
Zenodo. doi:10.5281/zenodo.25508780

Rules (meta.json "rules"):
1. Trade GLD, SLV and USO, each independently with the same rule. An open
   position has a weight of +1/3 (long) or -1/3 (short) of NAV (our choice of
   sizing); with no position the weight is 0 and the money stays in cash.
2. Use 1-minute bars from 09:30 to 16:00 New York time. These are the hours the
   paper states for its Nasdaq data; using them for commodities is our choice.
   Today's open is the 09:30 opening price, yesterday's close is the last price
   of the previous session, and the price at time t is the close of the last
   1-minute bar completed by t. No position is carried overnight.
3. For each half-hour check time t (10:00, 10:30, ..., 15:30) and each ETF,
   compute sigma(t) as the average, over the previous 20 sessions (today
   excluded, our choice), of |price at t on that day / that day's open - 1|.
4. Upper band at t = max(today's open, yesterday's close) x (1 + 1.5 x sigma(t)).
   Lower band at t = min(today's open, yesterday's close) x (1 - 1.5 x sigma(t)).
   Applying the width as a percentage of the starting level is our choice.
5. At every half hour from 10:00 to 15:30, if an ETF has no open position and its
   price is strictly above the upper band, go long; if strictly below the lower
   band, go short. An ETF holds one position at a time, and an open position is
   not reversed or added to by later signals (our choice).
6. Each position has a fixed stop 0.17% of the entry price against it and a
   profit target 1.5 times as far (0.255%) in its favour. These are the paper's
   Nasdaq values; using them unscaled on commodities is our choice. Check both
   after every 1-minute bar following the entry fill. A long exits if the bar's
   low is at or below the stop or its high is at or above the target; a short
   exits if the bar's high is at or above the stop or its low is at or below the
   target (touch trigger on the bar's high and low is our choice). The exit order
   is sent at once and fills one minute later. An ETF that exits is not
   re-entered at the same decision time; it may enter again at a later half-hour
   check.
7. Close every open position at the end of the day (decide one minute before the
   close). Each ETF may make at most 4 entries per day (counting per ETF is our
   choice).

Implementation notes
* Decisions are every minute from 10:00 to 15:58, plus "close-1".
* Early closes (13:00) are derived from the published NYSE calendar: the day
  after Thanksgiving, and 3 July and 24 December when they fall Monday to
  Thursday. On those days positions are closed at 12:59.
* The stop and target are measured from ctx.entry_price. Only bars ending after
  ctx.entry_date (the fill minute) are tested, and all of them each time.
* The strategy keeps no state, so the day's earlier entries (for the limit of 4)
  are counted by replaying the rule on today's bars: a fill at the close of the
  minute after the check, then the first bar touching the stop or target.
* A prior session counts towards sigma(t) only if its bars reach t (so half days
  are skipped for later times). A missing bar at t is replaced by the last
  completed bar of that day. With fewer than 20 such sessions the ETF is not
  traded at t. The oldest session in the window may be cut off and is not used.
* Prices are split and dividend adjusted, so yesterday's close and today's open
  are on the same basis.
* Unchanged tickers are returned as None (kept, not resized).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 1.0 / 3.0
SIGMA_SESSIONS = 20
BAND_MULT = 1.5
STOP = 0.0017
TARGET = 1.5 * STOP
MAX_ENTRIES = 4

# Times as minutes after midnight, New York.
FIRST_CHECK = 10 * 60
LAST_CHECK = 15 * 60 + 30
CHECK_STEP = 30
CHECKS = np.arange(FIRST_CHECK, LAST_CHECK + 1, CHECK_STEP)
NORMAL_CLOSE = 16 * 60
EARLY_CLOSE = 13 * 60
DECISIONS = [f"{m // 60:02d}:{m % 60:02d}" for m in range(FIRST_CHECK, NORMAL_CLOSE - 1)] + ["close-1"]


def _close_minute(date: pd.Timestamp) -> int:
    """Scheduled NYSE close of ``date``."""
    month, day, weekday = date.month, date.day, date.day_of_week
    after_thanksgiving = month == 11 and weekday == 4 and 23 <= day <= 29
    holiday_eve = ((month == 7 and day == 3) or (month == 12 and day == 24)) and weekday <= 3
    return EARLY_CLOSE if after_thanksgiving or holiday_eve else NORMAL_CLOSE


def _touched(side: int, entry: float, high: np.ndarray, low: np.ndarray) -> np.ndarray:
    """Which bars reach the stop or the target of a position."""
    if side > 0:
        return (low <= entry * (1.0 - STOP)) | (high >= entry * (1.0 + TARGET))
    return (high >= entry * (1.0 + STOP)) | (low <= entry * (1.0 - TARGET))


def _side(price: float, upper: float, lower: float) -> int:
    if price > upper:
        return 1
    if price < lower:
        return -1
    return 0


class Strategy(BaseStrategy):
    universe = ["GLD", "SLV", "USO"]
    rebalance = "I"
    bar = "1Min"
    fields = ["open", "high", "low", "close"]
    decision_times = DECISIONS
    lookback = 10_000

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        now = ctx.time.hour * 60 + ctx.time.minute
        held = ctx.holdings

        # End of day: flatten, no new entries.
        if now >= _close_minute(ctx.date) - 1:
            if not held:
                return None
            return {t: (0.0 if t in held else None) for t in self.universe}

        is_check = FIRST_CHECK <= now <= LAST_CHECK and now % CHECK_STEP == 0
        if not held and not is_check:
            return None

        changes: dict[str, float] = {}

        # Stops and targets of open positions.
        for ticker, weight in held.items():
            start = prices.index.searchsorted(ctx.entry_date[ticker], side="right")
            high = prices[("high", ticker)].to_numpy()[start:]
            low = prices[("low", ticker)].to_numpy()[start:]
            side = 1 if weight > 0 else -1
            if _touched(side, ctx.entry_price[ticker], high, low).any():
                changes[ticker] = 0.0

        # Entries: only tickers that were not held at this decision.
        if is_check:
            flat = [t for t in self.universe if t not in held]
            if flat:
                changes.update(self._entries(prices, ctx, flat, now))

        if not changes:
            return None
        return {t: changes.get(t) for t in self.universe}

    def _entries(self, prices: pd.DataFrame, ctx: Context, tickers: list[str], now: int) -> dict[str, float]:
        minute_all = prices.index.hour.to_numpy() * 60 + prices.index.minute.to_numpy()
        day_all = prices.index.day.to_numpy()
        tables = {f: prices[f] for f in self.fields}
        entries: dict[str, float] = {}

        for ticker in tickers:
            close_all = tables["close"][ticker].to_numpy()
            rows = np.flatnonzero(~np.isnan(close_all))
            if rows.size == 0:
                continue
            days = day_all[rows]
            if days[-1] != ctx.date.day:
                continue
            minute = minute_all[rows]
            close = close_all[rows]
            opens = tables["open"][ticker].to_numpy()[rows]

            # Session i covers rows starts[i]:starts[i + 1]; the last one is today.
            starts = np.concatenate(([0], np.flatnonzero(np.diff(days)) + 1, [rows.size]))
            sessions = len(starts) - 1
            if sessions < 2:
                continue
            today = starts[-2]

            total = np.zeros(CHECKS.size)
            count = np.zeros(CHECKS.size, dtype=int)
            for i in range(sessions - 2, 0, -1):
                a, b = starts[i], starts[i + 1]
                times = minute[a:b]
                pos = np.searchsorted(times, CHECKS, side="right") - 1
                use = (pos >= 0) & (times[-1] >= CHECKS) & (count < SIGMA_SESSIONS)
                total[use] += np.abs(close[a:b][pos[use]] / opens[a] - 1.0)
                count[use] += 1
                if count.min() >= SIGMA_SESSIONS:
                    break
            sigma = np.where(count == SIGMA_SESSIONS, total / SIGMA_SESSIONS, np.nan)

            today_open = opens[today]
            previous_close = close[today - 1]
            upper = max(today_open, previous_close) * (1.0 + BAND_MULT * sigma)
            lower = min(today_open, previous_close) * (1.0 - BAND_MULT * sigma)

            k = (now - FIRST_CHECK) // CHECK_STEP
            side = _side(close[-1], upper[k], lower[k])
            if side == 0:
                continue

            high = tables["high"][ticker].to_numpy()[rows][today:]
            low = tables["low"][ticker].to_numpy()[rows][today:]
            used = self._entries_before(now, minute[today:], close[today:], high, low, upper, lower)
            if used < MAX_ENTRIES:
                entries[ticker] = side * SLICE

        return entries

    def _entries_before(
        self,
        now: int,
        minute: np.ndarray,
        close: np.ndarray,
        high: np.ndarray,
        low: np.ndarray,
        upper: np.ndarray,
        lower: np.ndarray,
    ) -> int:
        """Replay today's checks before ``now`` and count the entries made."""
        entries = 0
        exit_decided = 0  # minute of the latest exit decision
        for k, check in enumerate(CHECKS):
            if check >= now or entries >= MAX_ENTRIES:
                break
            if check <= exit_decided:
                continue
            i = np.searchsorted(minute, check, side="right") - 1
            if i < 0:
                continue
            side = _side(close[i], upper[k], lower[k])
            if side == 0:
                continue
            entries += 1
            after = np.searchsorted(minute, check + 1, side="right")  # first bar after the fill
            touched = _touched(side, close[after - 1], high[after:], low[after:])
            exit_decided = minute[after + np.argmax(touched)] if touched.any() else NORMAL_CLOSE
        return entries
