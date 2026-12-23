"""Mixed-asset portfolio with a 15% real estate sleeve.

Paper: Delfim, J.-C. and Hoesli, M. E. R. (2019), "Real Estate in Mixed-Asset
Portfolios for Various Investment Horizons", The Journal of Portfolio
Management 45(7), 141-158. doi:10.3905/jpm.2019.45.7.141

Rules (meta.json "rules"):
1. Target weights: SPY 35%, IEF 25%, SHY 10%, VNQ 15%, DBC 15%. All weights
   are long-only and sum to 100%.
2. At each month-end, rebalance back to the target weights; trades execute at
   the next session's close.
3. There is no signal: the portfolio is always fully invested. Cash earns
   nothing, so the short-term bond sleeve is held in SHY.

Implementation notes
* rebalance = "M": the engine calls weights on the last session of each month
  (plus its one forced initial decision), and the strategy always returns the
  fixed targets, so holdings are reset to them every month and drift in between.
* No price history is needed; lookback = 1.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TARGET_WEIGHTS = {
    "SPY": 0.35,
    "IEF": 0.25,
    "SHY": 0.10,
    "VNQ": 0.15,
    "DBC": 0.15,
}


class Strategy(BaseStrategy):
    universe = ["SPY", "IEF", "SHY", "VNQ", "DBC"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {t: float(TARGET_WEIGHTS[t]) for t in self.universe}
