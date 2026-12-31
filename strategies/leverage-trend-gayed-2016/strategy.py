"""Leverage above the 200-Day Average.

Source: Michael A. Gayed, Charles V. Bilello (2016), "Leverage for the Long Run: A Systematic
Approach to Managing Risk and Magnifying Returns in Stocks".

Rules (meta.json "rules"):
1. Each session, compare SPY's close with the average of its last 200 closes, today's included.
2. If the close is above the average, hold 100% SSO (twice the S&P 500's daily return).
3. Otherwise hold cash. SPY itself is never traded.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

DAYS = 200


class Strategy(BaseStrategy):
    universe = ['SSO', 'SPY']
    rebalance = "D"
    lookback = 200

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        above = prices["SPY"].iloc[-1] > prices["SPY"].iloc[-DAYS:].mean()
        if above == ("SSO" in ctx.holdings):
            return None
        return {"SSO": 1.0 if above else 0.0}
