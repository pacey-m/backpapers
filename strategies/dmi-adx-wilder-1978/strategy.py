"""Wilder's Directional Movement (ADX).

Source: J. Welles Wilder Jr. (1978), "New Concepts in Technical Trading Systems".

Rules (meta.json "rules"):
1. The system runs separately on ten ETFs (SPY, EFA, EEM, IEF, TLT, GLD, SLV, USO, FXE, FXY),
   each with a 10% slice.
2. Signals are computed after each close from daily highs, lows and closes, and orders fill at
   the next open. A position is traded only when its side changes.
3. Compute +DI, -DI and ADX over 14 days with Wilder's smoothing.
4. With no position, take the side of the larger DI once ADX is above 25. Leave when the two DI
   lines cross.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.10
DAYS, STRONG = 14, 25.0


def smooth(x: np.ndarray, n: int) -> np.ndarray:
    """Wilder's average: a simple mean of the first n values, then 1/n of each new one."""
    out = np.full(len(x), np.nan)
    out[n - 1] = x[:n].mean()
    for i in range(n, len(x)):
        out[i] = out[i - 1] + (x[i] - out[i - 1]) / n
    return out


def side(h: np.ndarray, l: np.ndarray, c: np.ndarray) -> float:
    up, down = np.diff(h), -np.diff(l)
    plus = np.where((up > down) & (up > 0), up, 0.0)
    minus = np.where((down > up) & (down > 0), down, 0.0)
    tr = np.maximum(h[1:], c[:-1]) - np.minimum(l[1:], c[:-1])
    atr = np.maximum(smooth(tr, DAYS), 1e-12)
    di_up, di_down = 100 * smooth(plus, DAYS) / atr, 100 * smooth(minus, DAYS) / atr
    dx = 100 * np.abs(di_up - di_down) / np.maximum(di_up + di_down, 1e-12)
    adx = np.full(len(dx), np.nan)
    adx[DAYS - 1:] = smooth(dx[DAYS - 1:], DAYS)
    now = 0.0
    for i in range(2 * DAYS, len(dx)):
        way = float(np.sign(di_up[i] - di_down[i]))
        if now and way != now:
            now = 0.0
        if not now and adx[i] > STRONG:
            now = way
    return now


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
