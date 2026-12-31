"""Wilder's Parabolic Stop and Reverse.

Source: J. Welles Wilder Jr. (1978), "New Concepts in Technical Trading Systems".

Rules (meta.json "rules"):
1. The system runs separately on ten ETFs (SPY, EFA, EEM, IEF, TLT, GLD, SLV, USO, FXE, FXY),
   each with a 10% slice.
2. Signals are computed after each close from daily highs, lows and closes, and orders fill at
   the next open. A position is traded only when its side changes.
3. The stop starts at the last extreme price and moves towards the newest extreme by 2% of the
   gap a day, 2 points more after each new extreme, up to 20%. It never enters the range of the
   previous two days.
4. When the day's low (long) or high (short) passes the stop, reverse. Every market is always
   long or short.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.10
STEP, LIMIT = 0.02, 0.20


def side(h: np.ndarray, l: np.ndarray, c: np.ndarray) -> float:
    way, sar, best, speed = 1.0, l[0], h[0], STEP
    for i in range(1, len(c)):
        sar += speed * (best - sar)
        before = slice(max(0, i - 2), i)
        sar = min(sar, l[before].min()) if way > 0 else max(sar, h[before].max())
        if (l[i] < sar) if way > 0 else (h[i] > sar):
            way, sar, speed = -way, best, STEP
            best = l[i] if way < 0 else h[i]
        elif (h[i] > best) if way > 0 else (l[i] < best):
            best = h[i] if way > 0 else l[i]
            speed = min(speed + STEP, LIMIT)
    return way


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
