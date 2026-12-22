"""Size characteristic spread: long IWM, short IWB.

Paper: Daniel, K. (2012), "Testing Factor-Model Explanations of Market
Anomalies", Critical Finance Review 1(1), 103-139. doi:10.1561/104.00000003

Rules (meta.json "rules"):
1. At each month-end session, set the target weights to +0.5 for IWM and -0.5
   for IWB.
2. Hold the weights until the next month-end and then reset them to the same
   targets, which in practice means rebalancing back to +0.5/-0.5 each month.
3. No signal or filter is used: the position is always on, with gross exposure
   1.0 and net exposure 0.
4. No cash earns interest; the weights are fractions of NAV.

Implementation notes
* rebalance = "M": the engine calls weights at each month-end session, and the
  fixed targets are returned every time, so the drifted spread is reset to
  +0.5/-0.5 each month.
* The engine's forced first decision (two sessions before OOS_START, usually not
  a month-end) returns the same targets, so the spread is on from the start.
* No history is needed; lookback = 1.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_WEIGHT = 0.5    # IWM (small caps)
SHORT_WEIGHT = -0.5  # IWB (large caps)


class Strategy(BaseStrategy):
    universe = ["IWM", "IWB"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {"IWM": LONG_WEIGHT, "IWB": SHORT_WEIGHT}
