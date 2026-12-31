"""Coppock Curve.

Source: Edwin S. C. Coppock (1962), "Coppock's long-term buying guide, Barron's".

Rules (meta.json "rules"):
1. On the last session of each month, add the S&P 500's 14-month and 11-month returns, and take
   the 10-month weighted average of that sum (the newest month weighs most).
2. Hold 100% SPY if the curve is above zero, or below zero but higher than last month. Otherwise
   hold cash.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LONG, SHORT, SMOOTH = 14, 11, 10


def month_ends(prices: pd.DataFrame) -> pd.DataFrame:
    """The last close of each calendar month; the latest close is the current month's."""
    return prices.groupby(prices.index.to_period("M")).last()


class Strategy(BaseStrategy):
    universe = ['SPY']
    rebalance = "M"
    lookback = 560

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        m = month_ends(prices)["SPY"].to_numpy()
        change = (m[LONG:] / m[:-LONG] - 1) + (m[LONG:] / m[LONG - SHORT: len(m) - SHORT] - 1)
        w = np.arange(1, SMOOTH + 1) / (SMOOTH * (SMOOTH + 1) / 2)
        now, before = float(change[-SMOOTH:] @ w), float(change[-SMOOTH - 1: -1] @ w)
        return {"SPY": 1.0 if now > 0 or now > before else 0.0}
