"""Connors' RSI(2).

Source: Larry Connors, Cesar Alvarez (2008), "Short Term Trading Strategies That Work".

Rules (meta.json "rules"):
1. Decide five minutes before the close, using that price as today's close. Orders fill at the
   close.
2. Buy 100% SPY if it is above its 200-day average and its 2-day RSI (Wilder's smoothing) is
   below 5.
3. Sell when the price is above its 5-day average. No stop.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TREND, EXIT = 200, 5
DAYS, LOW = 2, 5.0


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


def daily_closes(prices: pd.DataFrame, ticker: str) -> np.ndarray:
    """Each session's last price in the window; today's is the one five minutes before the close."""
    p = prices[ticker]
    return p.groupby(p.index.normalize()).last().to_numpy()


class Strategy(BaseStrategy):
    universe = ['SPY']
    rebalance = "I"
    decision_times = ["close-1"]
    bar = "5Min"
    lookback = 15900

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        c = daily_closes(prices, "SPY")
        if "SPY" in ctx.holdings:
            return {"SPY": 0.0} if c[-1] > c[-EXIT:].mean() else None
        return {"SPY": 1.0} if c[-1] > c[-TREND:].mean() and rsi(c, DAYS)[-1] < LOW else None
