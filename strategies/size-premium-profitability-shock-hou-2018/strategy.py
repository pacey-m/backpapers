"""Size premium: beta-hedged small-cap minus large-cap ETF spread.

Paper: Hou, K. and van Dijk, M. A. (2018), "Resurrecting the Size Effect: Firm
Size, Profitability Shocks, and Expected Stock Returns", Review of Financial
Studies. doi:10.1093/rfs/hhy104

Rules (meta.json "rules"):
1. At each month-end decision date, compute daily simple returns of IJR and IVV
   over the last 252 sessions.
2. Estimate beta = cov(IJR, IVV) / var(IVV) over those returns. Clip beta to the
   range [0.5, 1.5].
3. Set the target weight of IJR to +0.5 and the weight of IVV to -0.5 * beta.
   Gross exposure is then at most 1.25.
4. Hold these weights until the next month-end. Any remaining capital stays in
   cash, earning nothing.
5. If fewer than 252 sessions of history are available, hold no position.

Implementation notes
* "The last 252 sessions" of returns means 252 daily returns, built from the
  last 253 closes up to and including the decision date. If fewer than 252
  complete return pairs are available, the strategy holds nothing (rule 5).
* Covariance and variance use the same normalisation (ddof=1), so it cancels
  in beta.
* If the variance of IVV returns is zero or not finite, beta is undefined and
  the strategy holds nothing (a simple reading; not expected in practice).
* The engine's forced initial decision is not a month-end; the same rule is
  applied there with the latest close.
* lookback = 300 sessions comfortably holds the 253 closes needed.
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
    universe = ["IJR", "IVV"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[["IJR", "IVV"]].iloc[-(WINDOW + 1):]
        rets = closes.pct_change().iloc[1:].dropna()
        if len(rets) < WINDOW:
            return {"IJR": 0.0, "IVV": 0.0}

        var_ivv = float(rets["IVV"].var(ddof=1))
        cov = float(rets["IJR"].cov(rets["IVV"], ddof=1))
        if not (math.isfinite(var_ivv) and math.isfinite(cov)) or var_ivv <= 0.0:
            return {"IJR": 0.0, "IVV": 0.0}

        beta = min(max(cov / var_ivv, BETA_MIN), BETA_MAX)
        return {"IJR": LONG_WEIGHT, "IVV": -LONG_WEIGHT * beta}
