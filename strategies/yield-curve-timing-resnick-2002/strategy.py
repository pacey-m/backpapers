"""Yield Curve Market Timing.

Source: Bruce G. Resnick, Gary L. Shoesmith (2002), "Using the Yield Curve to Time the Stock
Market".

Rules (meta.json "rules"):
1. On the last session of each month, average the 10-year Treasury yield minus the 13-week bill
   yield over that month.
2. Hold 100% SPY if the average is above zero, and cash otherwise.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context


class Strategy(BaseStrategy):
    universe = ['SPY', '^TNX', '^IRX']
    rebalance = "M"
    lookback = 45

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        spread = (prices["^TNX"] - prices["^IRX"]).ffill()
        this_month = spread[spread.index.to_period("M") == spread.index[-1].to_period("M")]
        hold = bool(this_month.mean() > 0)
        return None if hold == ("SPY" in ctx.holdings) else {"SPY": 1.0 if hold else 0.0}
