"""Hybrid Asset Allocation (HAA).

Source: Wouter J. Keller, Jan Willem Keuning (2023), "Dual and Canary Momentum with Rising
Yields/Inflation: Hybrid Asset Allocation (HAA)".

Rules (meta.json "rules"):
1. On the last session of each month, score each fund by the average of its 1-, 3-, 6- and
   12-month returns.
2. If TIP's score is zero or below, hold the better scoring of BIL and IEF.
3. Otherwise hold the four best of SPY, IWM, VEA, VWO, VNQ, DBC, IEF and TLT, a quarter each.
   Replace any with a score of zero or below by the better of BIL and IEF.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

RISKY = ["SPY", "IWM", "VEA", "VWO", "VNQ", "DBC", "IEF", "TLT"]
SAFE = ["BIL", "IEF"]
CANARY, TOP = "TIP", 4


def month_ends(prices: pd.DataFrame) -> pd.DataFrame:
    """The last close of each calendar month; the latest close is the current month's."""
    return prices.groupby(prices.index.to_period("M")).last()


class Strategy(BaseStrategy):
    universe = ['SPY', 'IWM', 'VEA', 'VWO', 'VNQ', 'DBC', 'IEF', 'TLT', 'BIL', 'TIP']
    rebalance = "M"
    lookback = 290

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        m = month_ends(prices)
        score = sum(m.iloc[-1] / m.iloc[-1 - k] - 1 for k in (1, 3, 6, 12)) / 4
        safe = max(SAFE, key=lambda t: score[t])
        w = dict.fromkeys(self.universe, 0.0)
        if score[CANARY] <= 0:
            w[safe] = 1.0
            return w
        for t in sorted(RISKY, key=lambda t: (-score[t], t))[:TOP]:
            w[t if score[t] > 0 else safe] += 1 / TOP
        return w
