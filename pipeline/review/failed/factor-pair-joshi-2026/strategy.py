"""Market-hedged momentum and low-volatility factor pair.

Paper: Joshi Ajay (2026), "Optimal Factor Portfolio Construction in the BSE 500
Universe", Zenodo. doi:10.5281/zenodo.25552917

Rules (meta.json "rules"):
1. Trade three ETFs: MTUM (momentum factor), USMV (minimum-volatility factor)
   and SPY (market hedge).
2. On the last session of each month, set the target weights to MTUM +0.50,
   USMV +0.50 and SPY -1.00 (net exposure zero, gross exposure 2.0).
3. There is no timing signal: the same target weights are restored at every
   month-end, and positions drift between rebalances.
4. If any of the three ETFs has no price on the decision date, hold no
   positions.

Implementation notes
* The engine's one forced initial decision, two sessions before OOS_START, is
  usually not a month-end. The same target weights are returned there, so the
  portfolio is invested when reporting starts.
* The full target weights are returned on every call, so drifted positions are
  restored to target at each month-end.
* No signal needs history, so lookback = 1 (the decision date's close only).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TARGET_WEIGHTS = {"MTUM": 0.50, "USMV": 0.50, "SPY": -1.00}


class Strategy(BaseStrategy):
    universe = ["MTUM", "USMV", "SPY"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        if close[self.universe].isna().any():
            return {}
        return dict(TARGET_WEIGHTS)
