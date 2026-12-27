"""Smart beta value tilt: long value, short growth.

Paper: Malkiel, B. G. (2014), "Is Smart Beta Really Smart?", The Journal of
Portfolio Management 40(5), 127. doi:10.3905/jpm.2014.40.5.127

Rules (meta.json "rules"):
1. Instruments: IWD (Russell 1000 Value ETF) and IWF (Russell 1000 Growth ETF).
2. Rebalance on the last trading session of each month.
3. Set the target weight of IWD to +100% of NAV and the target weight of IWF to
   -100% of NAV (equal dollar amounts long and short, gross exposure 200%).
4. There is no timing signal, filter or volatility scaling: both positions are
   always held and are reset to these weights at every month-end. Between
   rebalances the weights drift with prices.
5. If either ETF has no price on the decision date, hold no position.

Implementation notes
* "No price on the decision date" means a missing or non-finite value in the
  last row of ``prices``. Both weights are then set to zero.
* The engine's one forced initial decision, two sessions before OOS_START, is
  not a month-end. The same target weights apply there, so the spread is held
  when reporting starts.
* No signal is computed, so only the decision date's row is needed
  (lookback = 1).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TICKER = "IWD"
SHORT_TICKER = "IWF"
LEG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["IWD", "IWF"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        if not all(math.isfinite(close[t]) for t in self.universe):
            return {LONG_TICKER: 0.0, SHORT_TICKER: 0.0}
        return {LONG_TICKER: LEG_WEIGHT, SHORT_TICKER: -LEG_WEIGHT}
