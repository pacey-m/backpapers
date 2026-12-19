"""Low-carbon corporate bond tilt spread (ESG-aware vs broad IG credit).

Paper: Schoenmaker, D. (2021), "Greening monetary policy", Climate Policy.
doi:10.1080/14693062.2020.1868392

Rules (meta.json "rules"):
1. Universe: SUSC (long leg) and LQD (short leg).
2. At each month-end session, set the target weight of SUSC to +0.5 and the
   target weight of LQD to -0.5 (gross exposure 1.0, net 0).
3. Hold until the next month-end and reset to the same weights. No signal or
   filter is used; the position is always on.
4. Trades execute at the next session's close under the engine's standard cost.

Implementation notes
* No signal uses price history, so the weights are fixed. The engine's monthly
  schedule (rebalance = "M") resets the drifted legs to +0.5 / -0.5 at every
  month-end. The engine's one forced initial decision, which is not a month-end,
  opens the same position.
* lookback = 5 is only a minimal window. SUSC started trading in July 2017, so
  this window is filled before the 2018 start.
* Execution timing and costs (rule 4) are handled by the engine.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TICKER = "SUSC"
SHORT_TICKER = "LQD"
LONG_WEIGHT = 0.5
SHORT_WEIGHT = -0.5


class Strategy(BaseStrategy):
    universe = ["SUSC", "LQD"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {LONG_TICKER: LONG_WEIGHT, SHORT_TICKER: SHORT_WEIGHT}
