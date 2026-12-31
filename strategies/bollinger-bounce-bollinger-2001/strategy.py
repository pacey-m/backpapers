"""Buying below the Lower Bollinger Band.

Source: John Bollinger (2001), "Bollinger on Bollinger Bands".

Rules (meta.json "rules"):
1. Bands are SPY's 20-day average plus and minus two standard deviations.
2. Buy 100% SPY after a close below the lower band. Sell after a close at or above the 20-day
   average. Orders fill at the next close.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

DAYS, WIDTH = 20, 2.0


class Strategy(BaseStrategy):
    universe = ['SPY']
    rebalance = "D"
    lookback = 20

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        c = prices["SPY"].iloc[-DAYS:]
        if "SPY" in ctx.holdings:
            return {"SPY": 0.0} if c.iloc[-1] >= c.mean() else None
        return {"SPY": 1.0} if c.iloc[-1] < c.mean() - WIDTH * c.std(ddof=0) else None
