"""Smoothed RSI overbought/oversold reversal on AUD/USD.

Paper: Guarino, M. J., Poon, M. R. and Alibozek, A. R. (2014), "Forex Trading
System Development", Interactive Qualifying Project, Digital WPI.
https://digitalcommons.wpi.edu/iqp-all/1352

Rules (meta.json "rules"):
1. Trade only AUD_USD, on daily closes. After each session's close, compute the
   signal from all closes up to and including that day (daily bars are our
   choice).
2. Compute the 10-session RSI of the close with Wilder smoothing, as TradeStation
   does. Seed it at the 11th close: net average = (that close minus the close 10
   sessions earlier) / 10, total average = mean of the 10 absolute daily changes.
   On each later session, each average moves 1/10 of the way toward that day's
   change (net) or absolute change (total). RSI = 50 * (net / total + 1), or 50
   if the total is zero.
3. The signal line is the simple average of the latest 5 daily RSI values.
4. Go long when the signal line crosses above 30: the current value is above 30
   and the previous session's was at or below 30. This closes any short
   position.
5. Otherwise, go short when the signal line crosses below 70: the current value
   is below 70 and the previous session's was at or above 70. This closes any
   long position.
6. Hold the position until the opposite crossing occurs; a repeated signal in the
   same direction changes nothing. Before the first crossing in the price
   history, hold no position. Once a crossing has occurred the strategy is always
   either long or short.
7. A long position is +100% of NAV in AUD_USD and a short position is -100% of
   NAV (our choice of size). Orders fill at the next session's close.
8. The code also sets a trailing stop of 3.00 price units per unit held, measured
   from the most favourable price since entry. AUD_USD cannot move that far, so
   the stop never triggers and no stop logic has any effect.

Implementation notes
* ``expanding = True``: the Wilder averages and the position direction are carried
  forward from the first price, so each call recomputes them over the whole
  history. The direction is that of the most recent crossing.
* A new weight is returned only when the direction differs from the current
  holding; otherwise None, so the position is left to drift and is not rebalanced.
* No stop is coded (rule 8).
* lookback = 16 closes is the least that can show a crossing: 11 for the first
  RSI, 4 more for the first signal value and 1 more for a second one.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PAIR = "AUD_USD"
RSI_LENGTH = 10
SIGNAL_LENGTH = 5
OVERSOLD = 30.0
OVERBOUGHT = 70.0
SIZE = 1.0
MIN_CLOSES = RSI_LENGTH + SIGNAL_LENGTH + 1


def wilder_average(changes: np.ndarray) -> np.ndarray:
    """Wilder average, seeded with the mean of the first RSI_LENGTH changes."""
    seeded = np.concatenate(([changes[:RSI_LENGTH].mean()], changes[RSI_LENGTH:]))
    return pd.Series(seeded).ewm(alpha=1.0 / RSI_LENGTH, adjust=False).mean().to_numpy()


def signal_line(close: np.ndarray) -> np.ndarray:
    """Simple average of the latest SIGNAL_LENGTH values of the Wilder RSI."""
    changes = np.diff(close)
    net = wilder_average(changes)
    total = wilder_average(np.abs(changes))
    ratio = np.divide(net, total, out=np.zeros_like(net), where=total > 0.0)
    rsi = 50.0 * (ratio + 1.0)
    return np.convolve(rsi, np.ones(SIGNAL_LENGTH) / SIGNAL_LENGTH, mode="valid")


class Strategy(BaseStrategy):
    universe = [PAIR]
    rebalance = "D"
    lookback = MIN_CLOSES
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        close = prices[PAIR].dropna().to_numpy(dtype=float)
        if len(close) < MIN_CLOSES:
            return None

        signal = signal_line(close)
        current, previous = signal[1:], signal[:-1]
        go_long = (current > OVERSOLD) & (previous <= OVERSOLD)
        go_short = (current < OVERBOUGHT) & (previous >= OVERBOUGHT)
        # The long condition comes first, so it wins if both occur on one bar.
        events = np.where(go_long, 1, np.where(go_short, -1, 0))

        crossings = np.flatnonzero(events)
        if len(crossings) == 0:
            return None
        direction = int(events[crossings[-1]])

        held = ctx.holdings.get(PAIR, 0.0)
        if held * direction > 0.0:
            return None
        return {PAIR: direction * SIZE}
