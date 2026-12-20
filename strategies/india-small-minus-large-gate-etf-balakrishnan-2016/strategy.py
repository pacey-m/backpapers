"""India small-cap vs broad India ETF spread with a relative momentum gate.

Paper: Balakrishnan, A. (2016), "Size, Value, and Momentum Effects in Stock
Returns: Evidence from India", Vision: The Journal of Business Perspective.
doi:10.1177/0972262916628929

Rules (meta.json "rules"):
1. Universe: SMIN and INDA, both traded; decisions at the last session of each
   month using adjusted daily closes.
2. At each month-end compute the 6-month return of each ETF as
   close(t) / close(t - 126 sessions) - 1.
3. If the SMIN 6-month return is greater than the INDA 6-month return: set
   weight +0.5 in SMIN and -0.5 in INDA (dollar-neutral, gross exposure 1).
4. Otherwise: hold no position (both weights 0, all cash earning nothing).
5. Positions are held until the next month-end decision. Expected to be flat
   roughly 40-50% of the time.

Implementation notes
* close(t - 126 sessions) is the row 126 sessions before the decision row, so
  the window needs 127 rows; lookback = 150 leaves a margin.
* If either ETF lacks 127 rows of valid prices (or a return is not finite), the
  strategy holds no position.
* A tie (equal returns) is "otherwise": flat.
* The engine's forced first decision (not a month-end) uses the same rule on
  the latest close.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LOOKBACK_SESSIONS = 126
LEG_WEIGHT = 0.5
SMALL = "SMIN"
BROAD = "INDA"


class Strategy(BaseStrategy):
    universe = ["SMIN", "INDA"]
    rebalance = "M"
    lookback = 150

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {SMALL: 0.0, BROAD: 0.0}
        if len(prices) < LOOKBACK_SESSIONS + 1:
            return flat
        now = prices.iloc[-1]
        past = prices.iloc[-1 - LOOKBACK_SESSIONS]
        rets = {}
        for t in (SMALL, BROAD):
            p0, p1 = float(past[t]), float(now[t])
            if not (math.isfinite(p0) and math.isfinite(p1)) or p0 <= 0.0:
                return flat
            rets[t] = p1 / p0 - 1.0
        if rets[SMALL] > rets[BROAD]:
            return {SMALL: LEG_WEIGHT, BROAD: -LEG_WEIGHT}
        return flat
