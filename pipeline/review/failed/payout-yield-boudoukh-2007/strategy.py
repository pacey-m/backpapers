"""High payout yield minus market (buyback and shareholder-yield ETFs).

Paper: Boudoukh, J., Michaely, R., Richardson, M. P. and Roberts, M. R. (2007),
"On the Importance of Measuring Payout Yield: Implications for Empirical Asset
Pricing", The Journal of Finance 62(2), 877-915.
doi:10.1111/j.1540-6261.2007.01226.x

Rules (meta.json "rules"):
1. Universe: PKW (buyback ETF) and SYLD (shareholder-yield ETF) as the
   high-payout side, SPY as the market side.
2. Rebalance on the last session of each month.
3. Set the target weight of PKW to +0.50 and of SYLD to +0.50.
4. Set the target weight of SPY to -1.00, so the portfolio is dollar-neutral
   with gross exposure of 2.
5. There is no timing signal: the same target weights are restored every month,
   and the positions are always held.

Implementation notes
* The weights are fixed, so no price history is used beyond the decision date's
  close (lookback = 1).
* The target portfolio is held only when all three ETFs have a valid (finite,
  positive) price on the decision date; otherwise all weights are zero, so the
  portfolio is never left with only one side of the trade.
* The engine's one forced initial decision, before reporting starts, is not a
  month-end; it sets the same target weights.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TARGETS = {"PKW": 0.50, "SYLD": 0.50, "SPY": -1.00}


class Strategy(BaseStrategy):
    universe = ["PKW", "SYLD", "SPY"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        all_priced = all(
            math.isfinite(close[t]) and close[t] > 0.0 for t in self.universe
        )
        if not all_priced:
            return {t: 0.0 for t in self.universe}
        return dict(TARGETS)
