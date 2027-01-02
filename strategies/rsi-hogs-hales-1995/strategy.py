"""RSI overbought/oversold rule on lean hog futures.

Paper: Hales, J. W. and Hayenga, M. L. (1995), "Technical Analysis and Market
Efficiency in the Live Hog Futures Market", Proceedings of the NCR-134
Conference on Applied Commodity Price Analysis, Forecasting, and Market Risk
Management. doi:10.22004/ag.econ.285651

Rules (meta.json "rules"):
1. Trade only the front-month lean hog future (HE=F), the successor of the CME
   live hog contract. Evaluate the rule at every daily close.
2. Compute a 14-session Wilder RSI (length and smoothing are our choice) from
   daily percentage returns of the back-adjusted series. Gain = max(return, 0)
   and loss = max(-return, 0). Seed the two averages with the simple mean of the
   first 14 values, then update each as (13 x previous average + today's value)
   / 14. RSI = 100 x average gain / (average gain + average loss), or 50 if both
   are zero.
3. Use the RSI as a reversal oscillator. A buy signal occurs when today's RSI is
   at or below 30 and the previous session's was above 30. A sell signal occurs
   when today's RSI is at or above 70 and the previous session's was below 70.
   On a buy signal go long, and on a sell signal go short, reversing any
   opposite position. A signal in the direction already held changes nothing.
   Otherwise keep the current position (thresholds, crossing trigger and
   stop-and-reverse exit are our choice).
4. Stop loss (level and close-based check are our choice): close a long if the
   daily close is 5% or more below its entry price, and close a short if the
   close is 5% or more above its entry price. Then stay flat until the next new
   buy or sell signal. If an opposite signal occurs on the same day as the stop,
   follow the signal and reverse.
5. A long position has weight +1.0 and a short position -1.0 of NAV (our choice
   of size). The strategy is flat, with zero weight, before the first signal and
   after a stop.

Implementation notes
* expanding = True: the Wilder recursion runs over all history up to the
  decision date. lookback = 16 prices is the least that gives 15 returns, and so
  today's and the previous session's RSI.
* The current position and its entry price come from the engine. No position is
  reconstructed from before the first decision date: the strategy starts flat and
  waits for a new crossing.
* The stop is checked on daily closes only (a close-based stop).
* A same-direction signal changes nothing: it keeps the original entry price and
  does not cancel a stop hit on the same day. Only an opposite signal does.
* After a stop no state is needed, as only a fresh crossing opens a position.
* "No change" returns None, so a held position is not rebalanced daily.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "HE=F"
RSI_LENGTH = 14
BUY_LEVEL = 30.0
SELL_LEVEL = 70.0
STOP_LOSS = 0.05
SIZE = 1.0


def _wilder(values: np.ndarray) -> np.ndarray:
    """Wilder average, seeded with the simple mean of the first RSI_LENGTH values."""
    seeded = np.concatenate(([values[:RSI_LENGTH].mean()], values[RSI_LENGTH:]))
    return pd.Series(seeded).ewm(alpha=1.0 / RSI_LENGTH, adjust=False).mean().to_numpy()


def _rsi(gain: float, loss: float) -> float:
    total = gain + loss
    return 100.0 * gain / total if total > 0.0 else 50.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = RSI_LENGTH + 2
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if pd.isna(prices[TICKER].iloc[-1]):
            return None
        close = prices[TICKER].dropna().to_numpy(dtype=float)
        if len(close) < RSI_LENGTH + 2:
            return None

        returns = close[1:] / close[:-1] - 1.0
        gains = _wilder(np.maximum(returns, 0.0))
        losses = _wilder(np.maximum(-returns, 0.0))
        today = _rsi(float(gains[-1]), float(losses[-1]))
        previous = _rsi(float(gains[-2]), float(losses[-2]))

        buy = today <= BUY_LEVEL and previous > BUY_LEVEL
        sell = today >= SELL_LEVEL and previous < SELL_LEVEL
        held = ctx.holdings.get(TICKER, 0.0)

        # New or reversing signal: takes priority over the stop.
        if buy and held <= 0.0:
            return {TICKER: SIZE}
        if sell and held >= 0.0:
            return {TICKER: -SIZE}

        if held != 0.0:
            change = float(close[-1]) / ctx.entry_price[TICKER] - 1.0
            adverse = -change if held > 0.0 else change
            if adverse >= STOP_LOSS:
                return {TICKER: 0.0}
        return None
