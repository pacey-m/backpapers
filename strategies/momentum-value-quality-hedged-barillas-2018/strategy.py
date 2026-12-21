"""Hedged momentum, value and profitability factor blend.

Paper: Barillas, F. and Shanken, J. (2018), "Comparing Asset Pricing Models",
The Journal of Finance. doi:10.1111/jofi.12607

Rules (meta.json "rules"):
1. Universe: MTUM (momentum), VLUE (value), QUAL (quality/profitability) as
   long legs and SPY as the short leg.
2. At each month-end, set target weights: +0.25 in each of MTUM, VLUE and
   QUAL, and -0.75 in SPY.
3. Hold until the next month-end, then reset to the same weights (monthly
   rebalance, no other signal).
4. Gross exposure is 1.5 and net exposure is zero. No cash interest is assumed
   on uninvested cash.

Implementation notes
* The weights are static: no price signal is used, so prices are ignored.
  Between month-ends the holdings drift with prices (engine behaviour); each
  month-end decision resets them to the targets.
* The engine's forced initial decision (not a month-end) sets the same
  weights, so the portfolio is invested when reporting starts.
* lookback is kept small because no history is needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_WEIGHT = 0.25
HEDGE_WEIGHT = -0.75
LONGS = ["MTUM", "VLUE", "QUAL"]
HEDGE = "SPY"


class Strategy(BaseStrategy):
    universe = ["SPY", "MTUM", "VLUE", "QUAL"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: LONG_WEIGHT for t in LONGS}
        target[HEDGE] = HEDGE_WEIGHT
        return target
