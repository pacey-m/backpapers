"""Sector Relative Strength, Top Three.

Source: Mebane T. Faber (2010), "Relative Strength Strategies for Investing".

Rules (meta.json "rules"):
1. On the last session of each month, average each sector's returns over the last 1, 3, 6, 9 and
   12 months.
2. Hold the three sectors with the highest average, one third each.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MONTHS_BACK = (1, 3, 6, 9, 12)
TOP = 3


def month_ends(prices: pd.DataFrame) -> pd.DataFrame:
    """The last close of each calendar month; the latest close is the current month's."""
    return prices.groupby(prices.index.to_period("M")).last()


class Strategy(BaseStrategy):
    universe = ['XLB', 'XLE', 'XLF', 'XLI', 'XLK', 'XLP', 'XLU', 'XLV', 'XLY']
    rebalance = "M"
    lookback = 290

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        m = month_ends(prices)
        score = sum(m.iloc[-1] / m.iloc[-1 - k] - 1 for k in MONTHS_BACK) / len(MONTHS_BACK)
        best = sorted(self.universe, key=lambda t: (-score[t], t))[:TOP]
        return {t: 1 / TOP if t in best else 0.0 for t in self.universe}
