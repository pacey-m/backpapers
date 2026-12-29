"""Noise-band intraday momentum on Bitcoin.

Paper: Taylor-Casamayor (2026), "Do Popular Day-Trading Strategies Work",
Zenodo. doi:10.5281/zenodo.25508780

Rules (meta.json "rules"):
1. Trade BTC-USD only, using 1-minute bars and UTC days as sessions (00:00 to
   24:00). Every position is opened and closed within the same UTC day. The
   strategy is evaluated every minute from 00:01 to 23:59 (23:59 is close-1).
   Each order fills one minute after the decision.
2. Noise width at time of day t: for each of the previous 20 UTC days (today
   excluded), take the absolute value of (price at time t divided by that day's
   open, minus 1). Average the 20 values and multiply by 1.5. The open is the
   open of the day's first bar (00:00 UTC), and the price at t is the close of
   the 1-minute bar ending at t. No signal until 20 previous days are available.
3. Upper line = max(today's open, previous day's close) x (1 + width); lower
   line = min(today's open, previous day's close) x (1 - width). The previous
   day's close is the last price before 00:00 UTC.
4. Entries are considered only on the half hours from 00:30 to 23:30 UTC. If
   flat and the current price is above the upper line, go long with a weight of
   +1.0. If flat and it is below the lower line, go short with a weight of -1.0.
   Otherwise stay flat. While a position is open, new signals are ignored.
5. Each trade has a fixed stop 0.17% from its entry price and a target 1.5 times
   as far (0.255%).
6. Stops and targets are checked on every 1-minute bar after the entry has
   filled. Exit a long if the bar's low is at or below the stop or its high is
   at or above the target. Exit a short if the bar's high is at or above the
   stop or its low is at or below the target. The exit is a market order filled
   one minute after the decision. No new entry is made at the same evaluation
   as an exit.
7. At close-1 (23:59 UTC) close any open position. No more than 4 entries are
   allowed in one UTC day, long and short together.
8. Position size is 100% of NAV per trade, long or short. Otherwise cash.

Implementation notes
* A bar belongs to the UTC day in which it starts, so the bar ending 00:00 is
  the previous day's last bar. If a day's first minute is missing, the open of
  its first available bar is used.
* If some of the 20 previous days lack the bar ending at time t, the average
  uses the others, provided there are at least 15. Otherwise there is no signal.
* No state is kept between calls. The number of entries made earlier in the day
  is rebuilt by replaying the day's half-hour checks, fills, stops and targets
  from the bars. This is done only when a new entry is otherwise due.
* The open position and its entry price come from the engine. All bars since the
  entry fill are checked, so a missing minute cannot hide a stop or target.
* Comparisons with the band lines are strict; stops and targets trigger on touch.
* lookback = 21 days of 1-minute bars (20 previous days plus today), which the
  noise width requires.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
NOISE_DAYS = 20
MIN_NOISE_DAYS = 15
NOISE_MULTIPLIER = 1.5
STOP = 0.0017
TARGET = STOP * 1.5
SIZE = 1.0
MAX_ENTRIES = 4

MINUTE = pd.Timedelta(minutes=1)
HALF_HOUR = pd.Timedelta(minutes=30)
PREVIOUS_DAYS = pd.to_timedelta(np.arange(1, NOISE_DAYS + 1), unit="D")
DECISION_TIMES = [
    f"{minute // 60:02d}:{minute % 60:02d}" for minute in range(1, 23 * 60 + 59)
] + ["close-1"]


def _signal(
    index: pd.DatetimeIndex,
    opens: np.ndarray,
    closes: np.ndarray,
    today: pd.Timestamp,
    check: pd.Timestamp,
) -> int:
    """+1 above the upper line at ``check``, -1 below the lower line, else 0."""
    if index[0] > today - PREVIOUS_DAYS[-1] + MINUTE:
        return 0
    first_today = int(index.searchsorted(today, side="right"))
    end = int(index.searchsorted(check, side="right"))
    if first_today == 0 or end <= first_today:
        return 0

    day_starts = today - PREVIOUS_DAYS
    same_time = day_starts + (check - today)
    at = np.minimum(index.searchsorted(same_time), len(index) - 1)
    found = np.asarray(index[at] == same_time)
    if found.sum() < MIN_NOISE_DAYS:
        return 0
    first = index.searchsorted(day_starts, side="right")
    moves = np.abs(closes[at[found]] / opens[first[found]] - 1.0)
    width = NOISE_MULTIPLIER * moves.mean()

    today_open = opens[first_today]
    previous_close = closes[first_today - 1]
    price = closes[end - 1]
    if price > max(today_open, previous_close) * (1.0 + width):
        return 1
    if price < min(today_open, previous_close) * (1.0 - width):
        return -1
    return 0


def _first_hit(high: np.ndarray, low: np.ndarray, side: int, entry: float) -> int:
    """Position of the first bar that touches the stop or target, or -1."""
    if side > 0:
        hit = (low <= entry * (1.0 - STOP)) | (high >= entry * (1.0 + TARGET))
    else:
        hit = (high >= entry * (1.0 + STOP)) | (low <= entry * (1.0 - TARGET))
    where = np.flatnonzero(hit)
    return int(where[0]) if where.size else -1


def _entries_before(prices: pd.DataFrame, today: pd.Timestamp, now: pd.Timestamp) -> int:
    """Entries made today at checks before ``now``, replayed from the bars."""
    index = prices.index
    opens = prices[("open", TICKER)].to_numpy()
    high = prices[("high", TICKER)].to_numpy()
    low = prices[("low", TICKER)].to_numpy()
    closes = prices[("close", TICKER)].to_numpy()
    end = int(index.searchsorted(now, side="right"))

    entries = 0
    exit_time = today
    check = today + HALF_HOUR
    while check < now and entries < MAX_ENTRIES:
        if check > exit_time:
            side = _signal(index, opens, closes, today, check)
            if side != 0:
                entries += 1
                filled = int(index.searchsorted(check + MINUTE, side="right"))
                hit = _first_hit(high[filled:end], low[filled:end], side, closes[filled - 1])
                if hit < 0:
                    break
                exit_time = index[filled + hit]
        check += HALF_HOUR
    return entries


class Strategy(BaseStrategy):
    universe = ["BTC-USD"]
    rebalance = "I"
    lookback = (NOISE_DAYS + 1) * 1440
    decision_times = DECISION_TIMES
    bar = "1Min"
    fields = ["open", "high", "low", "close"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        now = ctx.time
        position = ctx.holdings.get(TICKER, 0.0)

        if now.hour == 23 and now.minute == 59:
            return {TICKER: 0.0} if position != 0.0 else None

        if position != 0.0:
            after_fill = int(prices.index.searchsorted(ctx.entry_date[TICKER], side="right"))
            hit = _first_hit(
                prices[("high", TICKER)].to_numpy()[after_fill:],
                prices[("low", TICKER)].to_numpy()[after_fill:],
                1 if position > 0.0 else -1,
                ctx.entry_price[TICKER],
            )
            return {TICKER: 0.0} if hit >= 0 else None

        # Flat: entries only on the half hours (00:00 is never a decision time).
        if now.minute not in (0, 30):
            return None
        today = now.normalize()
        side = _signal(
            prices.index,
            prices[("open", TICKER)].to_numpy(),
            prices[("close", TICKER)].to_numpy(),
            today,
            now,
        )
        if side == 0 or _entries_before(prices, today, now) >= MAX_ENTRIES:
            return None
        return {TICKER: SIZE * side}
