"""MACD Crossover on the S&P 500.

Source: Gerald Appel (1979), "The Moving Average Convergence-Divergence Trading Method".

Rules (meta.json "rules"):
1. MACD is SPY's 12-day exponential average minus its 26-day one. The signal line is the 9-day
   exponential average of MACD.
2. Hold 100% SPY while MACD is above the signal line, and cash otherwise. Checked at every
   close; orders fill at the next close.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FAST, SLOW, SIGNAL = 12, 26, 9


class Strategy(BaseStrategy):
    universe = ['SPY']
    rebalance = "D"
    lookback = 250

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        c = prices["SPY"]
        macd = c.ewm(span=FAST, adjust=False).mean() - c.ewm(span=SLOW, adjust=False).mean()
        up = bool(macd.iloc[-1] > macd.ewm(span=SIGNAL, adjust=False).mean().iloc[-1])
        return None if up == ("SPY" in ctx.holdings) else {"SPY": 1.0 if up else 0.0}
