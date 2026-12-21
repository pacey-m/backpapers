"""Counter-cyclical equity timing after strong multi-year returns.

Paper: Fuster, A., Hebert, B. M. and Laibson, D. (2011), "Natural Expectations,
Macroeconomic Dynamics, and Asset Pricing", NBER Macroeconomics Annual 26.
doi:10.1086/663989

Rules (meta.json "rules"):
1. At each month-end, compute R = ES=F cumulative return over the last 504
   sessions (about two years), from the back-adjusted price series.
2. If R > 40%, set the ES=F weight to -0.5 (short).
3. If 20% < R <= 40%, set the weight to 0 (flat).
4. If R <= 20%, set the weight to +1.0.
5. Hold until the next month-end. Expect the rule to be flat or short only a
   minority of the time, mostly after strong rallies.
6. Do nothing until 504 sessions of history are available.

Implementation notes
* R = close[t] / close[t-504] - 1, where close[t] is the last row of ``prices``
  (the decision date's close). This needs 505 rows, so lookback = 505.
* With fewer than 505 rows, or a missing or non-positive price, the strategy
  holds no position (weight 0).
* The back-adjusted series gives real contract returns across rolls, so the
  ratio of two prices is a valid cumulative return.
* The engine makes one forced first decision that is not a month-end. The rule
  is applied there in the same way, using the latest close.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "ES=F"
HORIZON = 504
UPPER = 0.40
LOWER = 0.20
SHORT_WEIGHT = -0.5
FLAT_WEIGHT = 0.0
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["ES=F"]
    rebalance = "M"
    lookback = HORIZON + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER]
        if len(close) < HORIZON + 1:
            return {TICKER: 0.0}
        now = float(close.iloc[-1])
        then = float(close.iloc[-(HORIZON + 1)])
        if not (math.isfinite(now) and math.isfinite(then)) or then <= 0.0:
            return {TICKER: 0.0}
        r = now / then - 1.0
        if r > UPPER:
            w = SHORT_WEIGHT
        elif r > LOWER:
            w = FLAT_WEIGHT
        else:
            w = LONG_WEIGHT
        return {TICKER: float(w)}
