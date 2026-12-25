"""Long-run IPO underperformance: short new listings, long small caps.

Paper: Ritter, J. R. (1991), "The Long-Run Performance of Initial Public
Offerings", The Journal of Finance. doi:10.2307/2328687

Rules (meta.json "rules"):
1. Rebalance at the last session of each month; trades execute at the next
   session's close.
2. If both IPO and IWM have a price on the decision date, set the weight of IPO
   to -0.50 (short 50% of NAV) and the weight of IWM to +0.50 (long 50% of NAV).
3. If either price is missing on the decision date, hold no position in both.
4. There is no timing signal: the dollar-neutral spread is held at all times and
   reset to these weights every month. The remaining capital stays in uninvested
   cash.

Implementation notes
* Only the decision date's row is used (lookback = 1). A missing price is not
  forward-filled.
* The target weights are returned at every decision, so the engine resets the
  drifted legs each month. The engine's one forced initial decision, which is
  not a month-end, applies the same rule.
* Trade execution, trading costs and the cost of the short position are handled
  by the engine.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT_TICKER = "IPO"
LONG_TICKER = "IWM"
LEG_SIZE = 0.50


class Strategy(BaseStrategy):
    universe = ["IPO", "IWM"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        both_priced = all(math.isfinite(close[t]) for t in self.universe)
        if not both_priced:
            return {SHORT_TICKER: 0.0, LONG_TICKER: 0.0}
        return {SHORT_TICKER: -LEG_SIZE, LONG_TICKER: LEG_SIZE}
