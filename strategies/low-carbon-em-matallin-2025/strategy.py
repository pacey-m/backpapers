"""Low-carbon minus broad emerging market equities.

Paper: Matallín-Sáez, J. C., Soler-Domínguez, A. and de Mingo-López, D. V. (2025),
"Low-Carbon Transition and Active Management: Evidence From Emerging Market
Funds", Business Ethics, the Environment & Responsibility. doi:10.1111/beer.70015

Rules (meta.json "rules"):
1. On the last session of each month, set the target weight of EEMX to +1.0
   (100% of NAV long).
2. On the same date, set the target weight of EEM to -1.0 (100% of NAV short).
3. There is no timing signal or lookback: the spread is held at all times and
   reset to these weights every month. Gross exposure is 2.0 and net exposure
   is zero.
4. If either ETF has no price on the decision date, hold no position in both.

Implementation notes
* lookback = 1: only the decision date's row is needed.
* "No price on the decision date" is read literally: if either ETF's close in
  that row is missing, both weights are 0. No earlier close is carried forward,
  although the extraction step's notes suggested doing so; the rules take
  precedence.
* The engine's one forced initial decision, before the reporting start, is not a
  month-end. The same weights are set there, because the spread is held at all
  times.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TICKER = "EEMX"
SHORT_TICKER = "EEM"
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["EEMX", "EEM"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        if not all(np.isfinite(close[t]) for t in self.universe):
            return {LONG_TICKER: 0.0, SHORT_TICKER: 0.0}
        return {LONG_TICKER: LONG_WEIGHT, SHORT_TICKER: SHORT_WEIGHT}
