"""GARCH mean-to-volatility threshold rule on gold.

Paper: Quartey, J. A., Osei-Anim, R. and Banahene, S. (2026), "Volatility
dynamics and regime switching in Ghanaian gold returns: Evidence from GARCH,
GJR-GARCH and time-varying-transition-probability models", International
Journal of Business, Economics and Management 13(1), 1-30.
doi:10.18488/62.v13i1.5370

Rules (meta.json "rules"):
1. On each session close, take the last 501 adjusted GLD closes and compute 500
   daily percentage log returns r_t = 100*ln(P_t/P_{t-1}). If fewer than 500
   returns are available, hold no position.
2. Mean: delta = the arithmetic mean of these 500 returns. Residuals:
   e_t = r_t - delta. Sample variance: s2 = the mean of e_t^2.
3. Fit a Gaussian GARCH(1,1) with variance targeting,
   h_t = omega + alpha*e_{t-1}^2 + beta*h_{t-1} with omega = s2*(1-alpha-beta),
   by grid search: alpha in {0.02, 0.04, ..., 0.20}, beta in
   {0.70, 0.72, ..., 0.98}, keeping only pairs with alpha+beta < 0.999. Start
   the recursion at h_1 = s2.
4. For each pair, compute the Gaussian log-likelihood sum of
   -0.5*(ln h_t + e_t^2/h_t) over the 500 returns, and pick the pair with the
   highest value.
5. Using the chosen pair, compute the one-day-ahead variance forecast
   h_{T+1} = omega + alpha*e_T^2 + beta*h_T, where T is the latest return.
6. Signal: ratio = delta / sqrt(h_{T+1}).
7. If ratio >= 0.05, target weight GLD = +1.0. If ratio <= -0.05, target
   weight GLD = -1.0. Otherwise target weight GLD = 0 (all cash).
8. Re-estimate and re-evaluate every session. Trades execute at the next
   session's close.

Implementation notes
* numpy only. The GARCH recursion is vectorised across all grid pairs: one loop
  over the 500 time steps updates an array with one h per (alpha, beta) pair.
  h is floored at 1e-8 for numerical safety.
* The grid is built on integer multiples of 0.02 so the alpha+beta < 0.999
  filter is exact (pairs summing to 1.00 are excluded).
* Ties in the likelihood are broken by the first pair in grid order (alpha
  ascending, then beta ascending), which is deterministic.
* If any price in the window is missing or non-positive, or the sample
  variance is zero, the strategy holds no position.
* The target weight is returned every session, as the rules describe a daily
  target; holdings are reset to exactly +1, -1 or 0 at each decision.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_RETURNS = 500
THRESHOLD = 0.05
H_FLOOR = 1e-8
STEP = 0.02
ALPHA_STEPS = range(1, 11)    # 0.02 .. 0.20
BETA_STEPS = range(35, 50)    # 0.70 .. 0.98
MAX_PERSISTENCE = 0.999


def _grid() -> tuple[np.ndarray, np.ndarray]:
    alphas, betas = [], []
    for i in ALPHA_STEPS:
        for j in BETA_STEPS:
            if (i + j) * STEP < MAX_PERSISTENCE - 1e-12:
                alphas.append(i * STEP)
                betas.append(j * STEP)
    return np.array(alphas), np.array(betas)


class Strategy(BaseStrategy):
    universe = ["GLD"]
    rebalance = "D"
    lookback = N_RETURNS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {"GLD": 0.0}
        px = prices["GLD"].to_numpy(dtype=float)[-(N_RETURNS + 1):]
        if len(px) < N_RETURNS + 1 or not np.all(np.isfinite(px)) or np.any(px <= 0.0):
            return flat

        r = 100.0 * np.diff(np.log(px))
        delta = float(r.mean())
        e = r - delta
        e2 = e ** 2
        s2 = float(e2.mean())
        if not np.isfinite(s2) or s2 <= 0.0:
            return flat

        alpha, beta = _grid()
        omega = s2 * (1.0 - alpha - beta)

        h = np.full(alpha.shape, max(s2, H_FLOOR))
        loglik = -0.5 * (np.log(h) + e2[0] / h)
        for t in range(1, N_RETURNS):
            h = np.maximum(omega + alpha * e2[t - 1] + beta * h, H_FLOOR)
            loglik = loglik - 0.5 * (np.log(h) + e2[t] / h)

        best = int(np.argmax(loglik))
        h_next = max(float(omega[best] + alpha[best] * e2[-1] + beta[best] * h[best]), H_FLOOR)
        ratio = delta / float(np.sqrt(h_next))
        if not np.isfinite(ratio):
            return flat

        if ratio >= THRESHOLD:
            return {"GLD": 1.0}
        if ratio <= -THRESHOLD:
            return {"GLD": -1.0}
        return flat
