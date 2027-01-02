"""Bitcoin long/short trend ensemble with volatility targeting.

Paper: Putri, G. and Sanjaya, D. A. (2026), "Robust Edge or Backtest Illusion?
Out-of-Sample Evidence on Trend-Following Strategies for Bitcoin", Enigma in
Economics 4(1), 44-55. doi:10.61996/economy.v4i1.133

Rules (meta.json "rules"):
1. Trade only BTC-USD. Every calendar day, after the daily close, recompute all
   signals from data up to and including that day; the resulting target weight
   is traded at the next day's close.
2. Three moving-average signals, n = 50, 100 and 200 days: +1 if today's close is
   above the simple average of the last n closes (today included), otherwise -1
   (the -1 for the short side is our choice).
3. Three time-series momentum signals, L = 63, 126 and 252 days: the sign (+1,
   -1, or 0 if exactly flat) of today's close divided by the close L days
   earlier, minus 1.
4. Two Donchian breakout signals with (entry, exit) lookbacks of (20, 10) and
   (55, 20) days. Each keeps a state of +1, 0 or -1. A flat state becomes +1
   when the close is above the highest high of the previous entry-lookback days,
   or -1 when the close is below the lowest low of those days. A long state goes
   flat when the close is below the lowest low of the previous exit-lookback
   days. A short state goes flat when the close is above the highest high of the
   previous exit-lookback days. After an exit, the opposite entry may be taken on
   the same day. Channels exclude today. (The use of highs and lows, the
   symmetric short side and the flat state are our choice.)
5. The ensemble signal is the equal-weighted average of the eight signals, a
   number between -1 and +1.
6. Volatility scaling: the multiplier is 0.50 divided by the annualised standard
   deviation of the last 30 daily close-to-close returns (annualised with the
   square root of 365, our choice), capped at 2 (applying the cap to the
   multiplier is our choice).
7. Long/short variant: the target weight of BTC-USD is the ensemble signal times
   the multiplier, positive for long and negative for short, so its absolute
   value never exceeds 2. The rest of the capital stays in cash.

Implementation notes
* The Donchian states are path dependent, so the strategy uses all history
  (expanding = True) and replays each state on every call, starting flat on the
  first day with a full entry channel.
* Within each Donchian step the exit of the current state is checked first, then,
  if flat, the entries.
* No position is held until all eight signals are defined (253 closes, for the
  252-day momentum).
* Volatility uses simple returns and the sample standard deviation. If it is zero
  or missing, the weight is zero.
* A target weight is returned every day (there are no "no change" days).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
MA_WINDOWS = (50, 100, 200)
MOMENTUM_LOOKBACKS = (63, 126, 252)
DONCHIAN_PAIRS = ((20, 10), (55, 20))  # (entry, exit) lookbacks
VOL_WINDOW = 30
DAYS_PER_YEAR = 365
TARGET_VOL = 0.50
MAX_MULTIPLIER = 2.0
MIN_CLOSES = max(MOMENTUM_LOOKBACKS) + 1


def donchian_state(close: pd.Series, high: pd.Series, low: pd.Series, entry: int, exit_: int) -> int:
    """State (+1, 0, -1) on the last day, replayed from the first full entry channel."""
    # Channels cover the previous days only, hence the shift.
    entry_high = high.rolling(entry).max().shift(1).tolist()
    entry_low = low.rolling(entry).min().shift(1).tolist()
    exit_high = high.rolling(exit_).max().shift(1).tolist()
    exit_low = low.rolling(exit_).min().shift(1).tolist()
    closes = close.tolist()

    state = 0
    for i in range(entry, len(closes)):
        price = closes[i]
        if state == 1 and price < exit_low[i]:
            state = 0
        elif state == -1 and price > exit_high[i]:
            state = 0
        if state == 0:
            if price > entry_high[i]:
                state = 1
            elif price < entry_low[i]:
                state = -1
    return state


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = MIN_CLOSES
    expanding = True
    fields = ["high", "low"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER]
        if len(close) < MIN_CLOSES:
            return {TICKER: 0.0}
        values = close.to_numpy(dtype=float)
        today = values[-1]

        recent = values[-(VOL_WINDOW + 1):]
        returns = recent[1:] / recent[:-1] - 1.0
        vol = float(np.std(returns, ddof=1)) * math.sqrt(DAYS_PER_YEAR)
        if not math.isfinite(vol) or vol <= 0.0:
            return {TICKER: 0.0}

        signals: list[float] = []
        for n in MA_WINDOWS:
            signals.append(1.0 if today > values[-n:].mean() else -1.0)
        for length in MOMENTUM_LOOKBACKS:
            change = today / values[-1 - length] - 1.0
            signals.append(float(np.sign(change)))
        high = ctx.bars["high"][TICKER]
        low = ctx.bars["low"][TICKER]
        for entry, exit_ in DONCHIAN_PAIRS:
            signals.append(float(donchian_state(close, high, low, entry, exit_)))

        ensemble = sum(signals) / len(signals)
        weight = ensemble * min(TARGET_VOL / vol, MAX_MULTIPLIER)
        if not math.isfinite(weight):
            return {TICKER: 0.0}
        return {TICKER: float(weight)}
