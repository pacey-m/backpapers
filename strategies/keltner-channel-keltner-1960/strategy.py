"""Keltner's Ten-Day Channel.

Source: Chester W. Keltner (1960), "How to Make Money in Commodities".

Rules (meta.json "rules"):
1. The system runs separately on ten ETFs (SPY, EFA, EEM, IEF, TLT, GLD, SLV, USO, FXE, FXY),
   each with a 10% slice.
2. Signals are computed after each close from daily highs, lows and closes, and orders fill at
   the next open. A position is traded only when its side changes.
3. The middle line is the 10-day average of (high + low + close) / 3. The channel is that line
   plus and minus the 10-day average of high minus low.
4. Go long after a close above the channel and short after a close below it, and keep that side
   until the opposite signal.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.10
DAYS = 10


def side(h: np.ndarray, l: np.ndarray, c: np.ndarray) -> float:
    """Always in the market: the direction of the latest close beyond the channel."""
    for i in range(len(c) - 1, DAYS - 2, -1):
        d = slice(i - DAYS + 1, i + 1)
        mid, half = ((h[d] + l[d] + c[d]) / 3).mean(), (h[d] - l[d]).mean()
        if c[i] > mid + half:
            return 1.0
        if c[i] < mid - half:
            return -1.0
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
