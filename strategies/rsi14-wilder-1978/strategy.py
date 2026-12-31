"""Wilder's 14-Day RSI.

Source: J. Welles Wilder Jr. (1978), "New Concepts in Technical Trading Systems".

Rules (meta.json "rules"):
1. The system runs separately on ten ETFs (SPY, EFA, EEM, IEF, TLT, GLD, SLV, USO, FXE, FXY),
   each with a 10% slice.
2. Signals are computed after each close from daily highs, lows and closes, and orders fill at
   the next open. A position is traded only when its side changes.
3. Compute the 14-day RSI of closes with Wilder's smoothing.
4. Buy when RSI rises above 30 from at or below it. Sell to cash when it falls below 70 from at
   or above it. Never short. The last signal within 250 sessions counts.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.10
DAYS, LOW, HIGH = 14, 30.0, 70.0


def smooth(x: np.ndarray, n: int) -> np.ndarray:
    """Wilder's average: a simple mean of the first n values, then 1/n of each new one."""
    out = np.full(len(x), np.nan)
    out[n - 1] = x[:n].mean()
    for i in range(n, len(x)):
        out[i] = out[i - 1] + (x[i] - out[i - 1]) / n
    return out


def rsi(c: np.ndarray, n: int) -> np.ndarray:
    d = np.diff(c)
    up, down = smooth(np.maximum(d, 0.0), n), smooth(np.maximum(-d, 0.0), n)
    total = up + down
    return np.where(total > 0, 100.0 * up / np.where(total > 0, total, 1.0), 50.0)


def side(h: np.ndarray, l: np.ndarray, c: np.ndarray) -> float:
    r = rsi(c, DAYS)
    for i in range(len(r) - 1, DAYS, -1):
        if r[i] > LOW >= r[i - 1]:
            return 1.0
        if r[i] < HIGH <= r[i - 1]:
            return 0.0
    return 0.0


class Strategy(BaseStrategy):
    universe = ['SPY', 'EFA', 'EEM', 'IEF', 'TLT', 'GLD', 'SLV', 'USO', 'FXE', 'FXY']
    rebalance = "I"
    decision_times = ["close"]
    bar = "1Day"
    fields = ["high", "low", "close"]
    lookback = 250

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None]:
        out: dict[str, float | None] = {}
        for t in self.universe:
            s = side(prices["high"][t].to_numpy(), prices["low"][t].to_numpy(), prices["close"][t].to_numpy())
            # An unchanged side keeps its position, so only signals trade.
            out[t] = None if s == np.sign(ctx.holdings.get(t, 0.0)) else s * SLICE
        return out
