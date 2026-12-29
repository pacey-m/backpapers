"""Fixed 40/40/20 mix of US equities, long Treasuries and gold.

Paper: Jiang, Y. (2026), "Risk-Return Effects of Multi-Asset Diversification:
Evidence from US Equity, Treasury, and Gold ETFs", Advances in Economics
Management and Political Sciences. doi:10.54254/2754-1169/2026.40293

Rules (meta.json "rules"):
1. Target weights are fixed at 40% SPY, 40% TLT and 20% GLD.
2. Rebalance daily: on every trading day, return the same target weights, so the
   portfolio is brought back to 40/40/20 after each day's price moves.
3. The weights are never estimated or changed from the data: there is no signal,
   lookback, trend filter or volatility scaling. The portfolio is always fully
   invested, long only and without leverage.

Implementation notes
* The target weights are returned on every decision date (never None), so the
  engine trades back to target each session. Orders fill at the next session's
  close, so holdings drift slightly from target in between.
* No history is needed; lookback = 1 is the smallest window the engine accepts
  and the prices are not read.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TARGET_WEIGHTS = {"SPY": 0.40, "TLT": 0.40, "GLD": 0.20}


class Strategy(BaseStrategy):
    universe = ["SPY", "TLT", "GLD"]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return dict(TARGET_WEIGHTS)
