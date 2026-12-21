"""Beta-hedged small-minus-large size spread.

Paper: Alquist, R., Israel, R. and Moskowitz, T. J. (2018), "Fact, Fiction,
and the Size Effect", The Journal of Portfolio Management.
doi:10.3905/jpm.2018.1.082

Rules (meta.json "rules"):
1. At each month-end, estimate beta of IWM daily returns on SPY daily returns
   over the last 252 sessions (covariance divided by SPY variance).
2. Clip beta to the range [0.5, 1.5].
3. Set target weights: IWM = +0.5, SPY = -0.5 * beta. Gross exposure is
   therefore at most 1.5.
4. Hold until the next month-end rebalance; no other filters.
5. Cash earns nothing.

Implementation notes
* Daily returns are simple returns of the adjusted closes. 252 returns need
  253 closes; with fewer (or with a missing price or zero SPY variance) the
  strategy holds no position, as the extraction notes ask.
* Covariance and variance both use ddof=1, so the normalisation cancels.
* lookback = 300 sessions comfortably holds the 253 closes needed.
* The engine's one forced first decision is not a month-end; the same rule is
  applied there on the latest 252 sessions.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

BETA_WINDOW = 252
BETA_MIN = 0.5
BETA_MAX = 1.5
LONG_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["IWM", "SPY"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices[["IWM", "SPY"]].iloc[-(BETA_WINDOW + 1):]
        if len(window) < BETA_WINDOW + 1 or window.isna().any().any():
            return {}
        rets = window.pct_change().iloc[1:]
        spy_var = float(rets["SPY"].var(ddof=1))
        cov = float(rets["IWM"].cov(rets["SPY"], ddof=1))
        if not (math.isfinite(spy_var) and math.isfinite(cov)) or spy_var <= 0.0:
            return {}
        beta = min(max(cov / spy_var, BETA_MIN), BETA_MAX)
        return {"IWM": LONG_WEIGHT, "SPY": -LONG_WEIGHT * beta}
