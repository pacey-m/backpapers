"""SPY/TLT/GLD 40/40/20 multi-asset diversification.

Paper: Jiang, Y. (2026), "Risk-Return Effects of Multi-Asset Diversification:
Evidence from US Equity, Treasury, and Gold ETFs", Advances in Economics
Management and Political Sciences. doi:10.54254/2754-1169/2026.40293

Rules (meta.json "rules"):
1. At each month-end session, set target weights SPY 0.40, TLT 0.40, GLD 0.20.
2. The weights sum to 1.0, with no leverage and no shorts.
3. No signal is used; the strategy is always fully invested and the monthly
   rebalance only restores the target weights.

Implementation notes
* The same fixed weights are returned at every decision, including the engine's
  forced initial decision (which is not a month-end).
* No history is needed. lookback = 1 is enough, because the weights ignore prices.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TARGET = {"SPY": 0.40, "TLT": 0.40, "GLD": 0.20}


class Strategy(BaseStrategy):
    universe = ["SPY", "TLT", "GLD"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {t: float(w) for t, w in TARGET.items()}
