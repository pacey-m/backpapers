"""Ichimoku Cloud.

Source: Goichi Hosoda (1969), "Ichimoku Kinko Hyo".

Rules (meta.json "rules"):
1. The system runs separately on ten ETFs (SPY, EFA, EEM, IEF, TLT, GLD, SLV, USO, FXE, FXY),
   each with a 10% slice.
2. Signals are computed after each close from daily highs, lows and closes, and orders fill at
   the next open. A position is traded only when its side changes.
3. Lines are the middle of the highest high and lowest low over 9 days (conversion), 26 days
   (base) and 52 days. The cloud lies between the average of conversion and base and the 52-day
   line, both from 26 sessions earlier.
4. Go long if the close is above the cloud and conversion is above base, short if both are
   below, and hold nothing otherwise.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.10
FAST, BASE, SLOW = 9, 26, 52


def middle(h: np.ndarray, l: np.ndarray, n: int, ago: int = 0) -> float:
    end = len(h) - ago
    return (h[end - n: end].max() + l[end - n: end].min()) / 2


def side(h: np.ndarray, l: np.ndarray, c: np.ndarray) -> float:
    conversion, base = middle(h, l, FAST), middle(h, l, BASE)
    # The cloud drawn at today's date was computed 26 sessions ago.
    a = (middle(h, l, FAST, BASE) + middle(h, l, BASE, BASE)) / 2
    b = middle(h, l, SLOW, BASE)
    if c[-1] > max(a, b) and conversion > base:
        return 1.0
    if c[-1] < min(a, b) and conversion < base:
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
