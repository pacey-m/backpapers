"""Aroon Indicator.

Source: Tushar S. Chande (1995), "A Time Price Oscillator (Aroon)".

Rules (meta.json "rules"):
1. The system runs separately on ten ETFs (SPY, EFA, EEM, IEF, TLT, GLD, SLV, USO, FXE, FXY),
   each with a 10% slice.
2. Signals are computed after each close from daily highs, lows and closes, and orders fill at
   the next open. A position is traded only when its side changes.
3. Over the last 25 days and today, count the days since the highest high and since the lowest
   low.
4. Go long if the high is more recent, and short if the low is. Hold nothing if both fell on the
   same day.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.10
DAYS = 25


def side(h: np.ndarray, l: np.ndarray, c: np.ndarray) -> float:
    """Whichever came more recently: the 25-day high (long) or the 25-day low (short)."""
    hi, lo = h[-DAYS - 1:][::-1], l[-DAYS - 1:][::-1]
    return float(np.sign(int(lo.argmin()) - int(hi.argmax())))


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
