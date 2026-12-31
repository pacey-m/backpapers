"""Selling Volatility in Calm Markets.

Source: David P. Simon, Jim Campasano (2014), "The VIX Futures Basis: Evidence and Trading
Strategies".

Rules (meta.json "rules"):
1. Each session, compare the VIX with the three-month VIX (VIX3M).
2. Hold 100% SVXY while the VIX is lower. Otherwise hold cash. Orders fill at the next close.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context


class Strategy(BaseStrategy):
    universe = ['SVXY', '^VIX', '^VIX3M']
    rebalance = "D"
    lookback = 2

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        contango = bool(prices["^VIX"].iloc[-1] < prices["^VIX3M"].iloc[-1])
        return None if contango == ("SVXY" in ctx.holdings) else {"SVXY": 1.0 if contango else 0.0}
