"""60/40 stocks and bonds (benchmark).

Not from a paper: the traditional balanced portfolio.

Rules (meta.json "rules"):
1. At each month-end, rebalance to 60% SPY and 40% AGG.

Between month-ends the weights drift with prices.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context


class Strategy(BaseStrategy):
    universe = ["SPY", "AGG"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {"SPY": 0.6, "AGG": 0.4}
