"""Quality-controlled size: profitable small caps (IJR) vs large caps (SPY).

Paper: Asness, C. S., Frazzini, A., Israel, R., Moskowitz, T. J. and
Pedersen, L. H. (2018), "Size matters, if you control your junk", Journal of
Financial Economics. doi:10.1016/j.jfineco.2018.05.006

Rules (meta.json "rules"):
1. At each month-end, compute daily simple returns of IJR and SPY over the
   last 252 sessions.
2. Estimate beta = covariance(IJR, SPY) / variance(SPY) over those 252
   sessions, and clip it to the range [0.5, 1.5].
3. Set the IJR weight to +0.5.
4. Set the SPY weight to -0.5 * beta.
5. Hold the weights until the next month-end. Trades execute at the next
   session's close.
6. If there are fewer than 252 sessions of history, hold no position
   (weights 0).

Implementation notes
* 252 daily returns need 253 closes. "Fewer than 252 sessions of history" is
  read as fewer than 252 daily returns, i.e. fewer than 253 rows in the
  window; then both weights are 0.
* Covariance and variance use the same degrees-of-freedom correction, so
  beta does not depend on it.
* If SPY's variance is zero or the estimate is not finite (should not happen
  with real data), no position is held.
* The engine's one forced initial decision is not a month-end; the same rule
  is applied there on the latest 252 returns.
* Gross exposure is at most 0.5 + 0.5 * 1.5 = 1.25.
* lookback = 300 sessions, comfortably more than the 253 closes needed.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252
BETA_MIN = 0.5
BETA_MAX = 1.5
LONG_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["IJR", "SPY"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {"IJR": 0.0, "SPY": 0.0}
        closes = prices[["IJR", "SPY"]].dropna()
        if len(closes) < WINDOW + 1:
            return flat
        rets = closes.pct_change().iloc[-WINDOW:]
        var_spy = float(rets["SPY"].var())
        cov = float(rets["IJR"].cov(rets["SPY"]))
        if not (math.isfinite(var_spy) and math.isfinite(cov)) or var_spy <= 0.0:
            return flat
        beta = min(max(cov / var_spy, BETA_MIN), BETA_MAX)
        return {"IJR": LONG_WEIGHT, "SPY": -LONG_WEIGHT * beta}
