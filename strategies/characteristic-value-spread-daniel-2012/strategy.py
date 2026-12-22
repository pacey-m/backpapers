"""Book-to-market characteristic spread: small value minus small growth.

Paper: Daniel, K. (2012), "Testing Factor-Model Explanations of Market
Anomalies", Critical Finance Review 1(1), 103-139. doi:10.1561/104.00000003

Rules (meta.json "rules"):
1. Universe: IWN (small-cap value) and IWO (small-cap growth).
2. At each month-end, set target weights of +0.5 for IWN and -0.5 for IWO
   (gross exposure 1.0, net zero).
3. Hold until the next month-end. Trades only occur to restore the weights.
4. No signal or timing filter is used: the position is always on.

Implementation notes
* rebalance = "M": the engine calls ``weights`` at each month-end (plus one
  forced initial decision before reporting starts). Each call returns the
  fixed targets, so the engine trades only the difference needed to restore
  +0.5 / -0.5 after a month of drift.
* No signal is computed, so lookback is the minimum (1 session).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_WEIGHT = 0.5    # IWN
SHORT_WEIGHT = -0.5  # IWO


class Strategy(BaseStrategy):
    universe = ["IWN", "IWO"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {"IWN": LONG_WEIGHT, "IWO": SHORT_WEIGHT}
