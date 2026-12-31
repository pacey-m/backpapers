"""All Weather Portfolio.

Source: Tony Robbins (2014), "Money: Master the Game".

Rules (meta.json "rules"):
1. Hold 30% SPY, 40% TLT, 15% IEF, 7.5% GLD and 7.5% DBC.
2. Go back to these weights on the last session of each December.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MIX = {"SPY": 0.30, "TLT": 0.40, "IEF": 0.15, "GLD": 0.075, "DBC": 0.075}


class Strategy(BaseStrategy):
    universe = ['SPY', 'TLT', 'IEF', 'GLD', 'DBC']
    rebalance = "M"
    lookback = 2

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        return dict(MIX) if not ctx.holdings or ctx.date.month == 12 else None
