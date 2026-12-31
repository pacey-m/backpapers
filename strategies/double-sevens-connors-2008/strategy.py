"""Connors' Double Sevens.

Source: Larry Connors, Cesar Alvarez (2008), "Short Term Trading Strategies That Work".

Rules (meta.json "rules"):
1. Decide five minutes before the close, using that price as today's close. Orders fill at the
   close.
2. Buy 100% SPY if it is above its 200-day average and at its lowest close in 7 days.
3. Sell when it is at its highest close in 7 days. No stop.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TREND, DAYS = 200, 7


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
            return {"SPY": 0.0} if c[-1] >= c[-DAYS:].max() else None
        return {"SPY": 1.0} if c[-1] > c[-TREND:].mean() and c[-1] <= c[-DAYS:].min() else None
