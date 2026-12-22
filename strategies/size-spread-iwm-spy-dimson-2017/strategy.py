"""Size premium: long IWM / short SPY monthly spread.

Paper: Dimson, E., Marsh, P. and Staunton, M. (2017), "Factor-Based Investing:
The Long-Term Evidence", The Journal of Portfolio Management 43(5), 15-37.
doi:10.3905/jpm.2017.43.5.015

Rules (meta.json "rules"):
1. At each month-end session, set target weights of +0.50 for IWM and -0.50
   for SPY (equal and opposite, gross exposure 1.0).
2. The weights are held constant, so each month-end rebalances back to
   +0.50 / -0.50. There is no signal and no filter.
3. The rest of the capital sits in cash, which earns nothing.

Implementation notes
* The same fixed weights are returned on every decision date, including the
  engine's one forced initial decision (which is not a month-end). Holdings
  drift between month-ends and are reset at each one.
* No signal uses price history, so a minimal lookback is enough.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_WEIGHT = 0.50
SHORT_WEIGHT = -0.50


class Strategy(BaseStrategy):
    universe = ["IWM", "SPY"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {"IWM": LONG_WEIGHT, "SPY": SHORT_WEIGHT}
