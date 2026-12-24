"""Growth minus value spread (war vulnerability of high book-to-market).

Paper: Abbassi, W., Kumari, V. and Pandey, D. K. (2022), "What makes firms
vulnerable to the Russia-Ukraine crisis?", The Journal of Risk Finance.
doi:10.1108/jrf-05-2022-0108

Rules (meta.json "rules"):
1. Rebalance on the last session of each month.
2. Target weights: IVW +0.5 and IVE -0.5, so gross exposure is 1.0 and net
   exposure is 0.
3. Weights are constant and there is no signal filter, so the position is
   always on.
4. Trades execute at the next session's close and incur the standard costs;
   monthly rebalancing only restores the 50/50 weights.

Implementation notes
* The same constant weights are returned on every decision date, including the
  engine's forced initial decision (not a month-end), so the spread is on from
  the start. Between month-ends the legs drift with prices.
* No signal is computed, so the lookback is minimal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TICKER = "IVW"
SHORT_TICKER = "IVE"
LEG_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["IVW", "IVE"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {LONG_TICKER: LEG_WEIGHT, SHORT_TICKER: -LEG_WEIGHT}
