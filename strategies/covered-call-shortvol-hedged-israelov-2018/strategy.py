"""Covered-call ETF short-volatility leg, beta-hedged.

Paper: Israelov, R., Klein, M. and Tummala, H. (2018), "Covering the world:
global evidence on covered calls", The Journal of Risk.
doi:10.21314/jor.2018.394

Rules (meta.json "rules"):
1. Universe: long XYLD, short SPY. Decide at the last session of each month.
2. Take the last 252 sessions of daily returns for XYLD and SPY. Estimate beta
   as cov(XYLD, SPY) / var(SPY) using simple OLS with an intercept. Clip beta
   to the range [0.3, 1.0].
3. Target weights: XYLD = +1.0 and SPY = -beta. Gross exposure is at most 2.0,
   and the rest of the capital stays in cash.
4. If fewer than 252 sessions of history are available for XYLD, hold no
   position (all weights 0).
5. Hold the weights until the next month-end rebalance.

Implementation notes
* Daily simple returns from adjusted closes, up to and including the decision
  date. 252 returns need 253 prices; lookback = 300 leaves room.
* The OLS slope with an intercept equals the sample covariance divided by the
  sample variance, both computed with the same ddof.
* Only sessions where both XYLD and SPY returns are available are used. If
  fewer than 252 such returns exist, or SPY's variance is zero (beta
  undefined), all weights are 0.
* Since beta <= 1.0, gross exposure 1 + beta never exceeds 2.0.
* Rule 5 is the monthly schedule itself: the engine holds (and lets drift) the
  positions between month-end decisions.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252
BETA_MIN = 0.3
BETA_MAX = 1.0
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["XYLD", "SPY"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {"XYLD": 0.0, "SPY": 0.0}
        rets = prices[["XYLD", "SPY"]].pct_change().dropna()
        if len(rets) < WINDOW:
            return flat
        window = rets.iloc[-WINDOW:]
        x = window["SPY"].to_numpy(dtype=float)
        y = window["XYLD"].to_numpy(dtype=float)
        var_spy = float(np.var(x, ddof=1))
        if not np.isfinite(var_spy) or var_spy <= 0.0:
            return flat
        cov = float(np.cov(y, x, ddof=1)[0, 1])
        beta = cov / var_spy
        if not np.isfinite(beta):
            return flat
        beta = min(max(beta, BETA_MIN), BETA_MAX)
        return {"XYLD": LONG_WEIGHT, "SPY": -float(beta)}
