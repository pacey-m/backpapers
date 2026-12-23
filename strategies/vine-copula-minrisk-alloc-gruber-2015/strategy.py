"""Dependence-aware minimum-risk multi-asset allocation (vine copula proxy).

Paper: Gruber, L. and Czado, C. (2015), "Sequential Bayesian Model Selection of
Regular Vine Copulas", Bayesian Analysis. doi:10.1214/14-ba930

Rules (meta.json "rules"):
1. At each month-end, take the last 250 daily adjusted-close returns of the
   nine ETFs.
2. Estimate the covariance matrix as 0.7 times the sample covariance plus 0.3
   times a diagonal matrix of the sample variances (shrinkage toward zero
   correlation).
3. Find the long-only weights that minimise w'Σw, with weights summing to 1 and
   each weight capped at 40%. Use projected gradient descent or a similar
   deterministic iteration, starting from equal weights, for a fixed 2000
   iterations.
4. Hold these target weights until the next month-end. Trades execute at the
   next session's close. No leverage and no shorting.

Implementation notes
* lookback = 251 sessions gives 250 daily simple returns. Rows with a NaN in
  any column are dropped; if fewer than 250 returns remain, the strategy
  returns None (no change).
* Sample covariance uses ddof=1. The gradient of w'Σw is 2Σw; the step size is
  1 / (2 * largest eigenvalue of Σ).
* After each gradient step the weights are projected onto the capped simplex
  {sum w = 1, 0 <= w <= 0.4}: the shift tau with sum(clip(v - tau, 0, 0.4)) = 1
  is found by a fixed 100-step bisection, then v - tau is clipped to [0, 0.4].
* The engine's forced first decision (not a month-end) uses the same rules on
  the latest 250 returns.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_RETURNS = 250
SHRINK = 0.3
CAP = 0.40
N_ITER = 2000
BISECT_ITER = 100


def _project_capped_simplex(v: np.ndarray, cap: float) -> np.ndarray:
    lo = float(v.min()) - cap
    hi = float(v.max())
    for _ in range(BISECT_ITER):
        mid = 0.5 * (lo + hi)
        if np.clip(v - mid, 0.0, cap).sum() > 1.0:
            lo = mid
        else:
            hi = mid
    return np.clip(v - 0.5 * (lo + hi), 0.0, cap)


class Strategy(BaseStrategy):
    universe = ["SPY", "EFA", "EEM", "VNQ", "TLT", "IEF", "LQD", "GLD", "DBC"]
    rebalance = "M"
    lookback = N_RETURNS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        px = prices[self.universe]
        rets = px.pct_change().iloc[1:].dropna(how="any").iloc[-N_RETURNS:]
        if len(rets) < N_RETURNS:
            return None

        sample = rets.cov(ddof=1).to_numpy(dtype=float)
        sigma = (1.0 - SHRINK) * sample + SHRINK * np.diag(np.diag(sample))
        lam_max = float(np.linalg.eigvalsh(sigma).max())
        if not np.isfinite(lam_max) or lam_max <= 0.0:
            return None
        step = 1.0 / (2.0 * lam_max)

        n = len(self.universe)
        w = np.full(n, 1.0 / n)
        for _ in range(N_ITER):
            w = _project_capped_simplex(w - step * 2.0 * (sigma @ w), CAP)

        if not np.all(np.isfinite(w)):
            return None
        return {t: float(w[i]) for i, t in enumerate(self.universe)}
