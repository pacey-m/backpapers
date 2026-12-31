"""Connors' VIX Stretch.

Source: Larry Connors, Cesar Alvarez (2008), "Short Term Trading Strategies That Work".

Rules (meta.json "rules"):
1. Buy 100% SPY if it is above its 200-day average and the VIX has closed at least 5% above its
   10-day average on each of the last three sessions.
2. Sell when SPY's 2-day RSI closes above 65. Orders fill at the next close.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TREND, VIX_DAYS, STRETCH, IN_A_ROW = 200, 10, 1.05, 3
RSI_DAYS, RSI_EXIT = 2, 65.0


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


class Strategy(BaseStrategy):
    universe = ['SPY', '^VIX']
    rebalance = "D"
    lookback = 220

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        c, vix = prices["SPY"], prices["^VIX"]
        if "SPY" in ctx.holdings:
            return {"SPY": 0.0} if rsi(c.to_numpy(), RSI_DAYS)[-1] > RSI_EXIT else None
        stretched = (vix >= STRETCH * vix.rolling(VIX_DAYS).mean()).iloc[-IN_A_ROW:].all()
        return {"SPY": 1.0} if stretched and c.iloc[-1] > c.iloc[-TREND:].mean() else None
