"""Lane's Stochastic Oscillator.

Source: George C. Lane (1984), "Lane's Stochastics".

Rules (meta.json "rules"):
1. The system runs separately on ten ETFs (SPY, EFA, EEM, IEF, TLT, GLD, SLV, USO, FXE, FXY),
   each with a 10% slice.
2. Signals are computed after each close from daily highs, lows and closes, and orders fill at
   the next open. A position is traded only when its side changes.
3. %K is the close's place in the 14-day range (0 to 100), averaged over 3 days. %D is the 3-day
   average of %K.
4. Buy when %K crosses above %D after being below 20. Sell to cash when %K crosses below %D
   after being above 80. Never short.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.10
DAYS, SMOOTH, LOW, HIGH = 14, 3, 20.0, 80.0


def side(h: np.ndarray, l: np.ndarray, c: np.ndarray) -> float:
    top, bottom = pd.Series(h).rolling(DAYS).max(), pd.Series(l).rolling(DAYS).min()
    raw = 100 * (pd.Series(c) - bottom) / (top - bottom).clip(lower=1e-12)
    k = raw.rolling(SMOOTH).mean()
    d = k.rolling(SMOOTH).mean().to_numpy()
    k = k.to_numpy()
    for i in range(len(c) - 1, DAYS + 2 * SMOOTH, -1):
        if k[i] > d[i] and k[i - 1] <= d[i - 1] and k[i - 1] < LOW:
            return 1.0
        if k[i] < d[i] and k[i - 1] >= d[i - 1] and k[i - 1] > HIGH:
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
