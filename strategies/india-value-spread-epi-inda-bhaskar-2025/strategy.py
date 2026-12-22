"""India value spread: earnings-weighted minus cap-weighted India ETF.

Paper: Bhaskar A V and Tandan, P. (2025), "A Study of Anomalies on Indian Stock
Market", International Journal of Science Architecture Technology and
Environment. doi:10.63680/g0plkjhhf86554s49

Rules (meta.json "rules"):
1. Universe: EPI and INDA only.
2. At each month-end (last NYSE session), set target weights +0.5 for EPI and
   -0.5 for INDA (gross exposure 1, roughly market-neutral).
3. There is no timing signal: the position is held at all times and rebalanced
   back to +0.5/-0.5 each month-end.
4. Trades execute at the next session close per the engine convention.

Implementation notes
* The weights are static, so ``prices`` is not used. Every monthly decision
  (and the engine's one forced initial decision, which is not a month-end)
  returns the same targets, which rebalances drifted holdings back to +0.5/-0.5.
* lookback = 1: no history is needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_WEIGHT = 0.5    # EPI, earnings-weighted
SHORT_WEIGHT = -0.5  # INDA, cap-weighted


class Strategy(BaseStrategy):
    universe = ["EPI", "INDA"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {"EPI": LONG_WEIGHT, "INDA": SHORT_WEIGHT}
