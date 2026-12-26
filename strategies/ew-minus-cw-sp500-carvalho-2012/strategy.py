"""Equal-weight minus cap-weight S&P 500 spread.

Paper: de Carvalho, R. L., Lu, X. L. and Moulin, P. (2012), "Demystifying Equity
Risk-Based Strategies: A Simple Alpha plus Beta Description", The Journal of
Portfolio Management 38(3). doi:10.3905/jpm.2012.38.3.056

Rules (meta.json "rules"):
1. Rebalance on the last session of each month.
2. Take the S&P 500 members as of the decision date that have a valid adjusted
   close on that date. SPY is not counted among them. Call their number N.
3. Give each of these N stocks a weight of +1/N, so the long side totals 100%
   of NAV.
4. Give SPY a weight of -1.0 (short 100% of NAV).
5. All other instruments have zero weight. Between rebalances the positions are
   left to drift.
6. If SPY has no valid close on the decision date, or fewer than 100 members
   have one, hold no positions.

Implementation notes
* A "valid" close is a finite, positive value in the decision date's row.
  Nothing is forward-filled.
* The long side totals 0.999999 rather than exactly 1, so that floating-point
  rounding cannot push gross exposure above the engine's limit of 2.
* The engine's one forced initial decision, before OOS_START, need not be a
  month-end. The same rules are applied to that date's closes.
* Only the decision date's closes are used, so lookback = 1.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HEDGE = "SPY"
HEDGE_WEIGHT = -1.0
LONG_TOTAL = 0.999999
MIN_MEMBERS = 100


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        valid = close[np.isfinite(close) & (close > 0.0)]
        members = [ticker for ticker in valid.index if ticker != HEDGE]
        if HEDGE not in valid.index or len(members) < MIN_MEMBERS:
            return {}

        long_weight = LONG_TOTAL / len(members)
        target = {ticker: long_weight for ticker in members}
        target[HEDGE] = HEDGE_WEIGHT
        return target
