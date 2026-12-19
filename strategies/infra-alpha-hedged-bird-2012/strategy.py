"""Infrastructure excess return, market-hedged.

Paper: Bird, R., Liem, H. and Thorp, S. (2012), "Infrastructure: Real Assets
and Real Returns", European Financial Management.
doi:10.1111/j.1468-036x.2012.00650.x

Rules (meta.json "rules"):
1. At each month-end, take the last 252 daily returns of IGF and SPY.
2. Estimate beta as cov(IGF, SPY) / var(SPY) over those 252 days, and clip it
   to the range 0 to 1.5.
3. Set the IGF weight to +1.0 and the SPY weight to -beta. Gross exposure is
   therefore at most 2.5, so scale both weights down proportionally if gross
   exposure exceeds 2.
4. Hold until the next month-end, then recompute. The position is always on,
   and there is no cash sleeve.

Implementation notes
* Daily returns are simple returns of adjusted closes; 252 returns need 253
  closes, so lookback = 260 leaves a margin.
* Covariance and variance both use the sample (ddof=1) estimator, so the ratio
  is the usual OLS beta.
* If gross exposure 1 + beta exceeds 2, both weights are multiplied by
  2 / gross (at beta = 1.5: IGF +0.8, SPY -1.2).
* If beta cannot be computed (zero or undefined SPY variance), it is treated
  as 0 (IGF unhedged at +1.0). This is a guard, not part of the rules.
* The engine's forced first decision is not a month-end; the rule is applied
  there in the same way.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252
BETA_MIN = 0.0
BETA_MAX = 1.5
LONG_WEIGHT = 1.0
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = ["IGF", "SPY"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        rets = prices[["IGF", "SPY"]].pct_change().iloc[-WINDOW:].dropna()
        var_spy = float(rets["SPY"].var(ddof=1)) if len(rets) > 1 else float("nan")
        cov = float(rets["IGF"].cov(rets["SPY"], ddof=1)) if len(rets) > 1 else float("nan")

        if math.isfinite(var_spy) and math.isfinite(cov) and var_spy > 0.0:
            beta = min(max(cov / var_spy, BETA_MIN), BETA_MAX)
        else:
            beta = 0.0

        w_igf = LONG_WEIGHT
        w_spy = -beta
        gross = abs(w_igf) + abs(w_spy)
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross
            w_igf *= scale
            w_spy *= scale

        return {"IGF": float(w_igf), "SPY": float(w_spy)}
