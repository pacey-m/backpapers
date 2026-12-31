"""Commodity Channel Index.

Source: Donald R. Lambert (1980), "Commodity Channel Index: Tool for Trading Cyclic Trends".

Rules (meta.json "rules"):
1. The system runs separately on ten ETFs (SPY, EFA, EEM, IEF, TLT, GLD, SLV, USO, FXE, FXY),
   each with a 10% slice.
2. Signals are computed after each close from daily highs, lows and closes, and orders fill at
   the next open. A position is traded only when its side changes.
3. CCI is the typical price (high + low + close) / 3 minus its 20-day average, over 0.015 times
   the mean absolute deviation.
4. Go long while CCI is above +100 and short while it is below -100. Hold nothing in between.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.10
DAYS, LEVEL = 20, 100.0


def side(h: np.ndarray, l: np.ndarray, c: np.ndarray) -> float:
    typical = (h[-DAYS:] + l[-DAYS:] + c[-DAYS:]) / 3
    spread = np.abs(typical - typical.mean()).mean()
    cci = (typical[-1] - typical.mean()) / (0.015 * spread) if spread > 0 else 0.0
    return 1.0 if cci > LEVEL else -1.0 if cci < -LEVEL else 0.0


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
