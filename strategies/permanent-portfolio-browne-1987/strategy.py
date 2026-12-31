"""The Permanent Portfolio.

Source: Harry Browne (1987), "Why the Best-Laid Investment Plans Usually Go Wrong".

Rules (meta.json "rules"):
1. Hold 25% each of SPY, TLT, GLD and BIL.
2. Go back to equal parts on the last session of December, and on any month-end when a part is
   below 15% or above 35%.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LOW, HIGH = 0.15, 0.35


class Strategy(BaseStrategy):
    universe = ['SPY', 'TLT', 'GLD', 'BIL']
    rebalance = "M"
    lookback = 2

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        held = [ctx.holdings.get(t, 0.0) for t in self.universe]
        if min(held) < LOW or max(held) > HIGH or ctx.date.month == 12:
            return {t: 1 / len(self.universe) for t in self.universe}
        return None
