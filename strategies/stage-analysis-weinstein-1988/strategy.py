"""Weinstein's 30-Week Average on Sectors.

Source: Stan Weinstein (1988), "Secrets for Profiting in Bull and Bear Markets".

Rules (meta.json "rules"):
1. On the last session of each week, compute the average of each sector's last 30 weekly closes.
2. Buy a one-ninth slice if the close is above the average and the average is higher than a week
   ago.
3. Sell the slice when the weekly close is below the average.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WEEKS = 30


class Strategy(BaseStrategy):
    universe = ['XLB', 'XLE', 'XLF', 'XLI', 'XLK', 'XLP', 'XLU', 'XLV', 'XLY']
    rebalance = "W"
    lookback = 170

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        w = prices.groupby(prices.index.to_period("W")).last()
        now, before, close = w.iloc[-WEEKS:].mean(), w.iloc[-WEEKS - 1: -1].mean(), w.iloc[-1]
        out: dict[str, float | None] = {}
        for t in self.universe:
            if t in ctx.holdings:
                out[t] = 0.0 if close[t] < now[t] else None
            else:
                out[t] = 1 / len(self.universe) if close[t] > now[t] > before[t] else None
        return out
