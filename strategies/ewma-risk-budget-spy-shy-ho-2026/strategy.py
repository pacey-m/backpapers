"""Margin-calibrated EWMA risk-budget allocation between SPY and SHY.

Paper: Ho, H., Cha, J., Min, H. S., Pham, L. K. and Luong, H. T. H. (2026),
"When Does Uncertainty Calibration Exhaust the Risk Budget? Mathematical
Feasibility Analysis and a Convergence-Audited Neural-EWMA Comparison",
International Journal of Financial Studies. doi:10.3390/ijfs14110327

Rules (meta.json "rules"):
1. Use daily log returns of SPY and SHY computed from adjusted closes.
2. EWMA covariance: initialise the 2x2 covariance matrix with the sample
   covariance of the first 60 daily returns in the available window. Then
   update it recursively with RiskMetrics decay lambda = 0.94
   (S_t = 0.94*S_{t-1} + 0.06*r_t r_t'). The forecast at a date uses returns up
   to and including that date. Annualise by multiplying by 252.
3. Calibration scores: starting from the current decision date, split the
   history into non-overlapping 5-session blocks going backwards. Only matured
   blocks count, meaning the block's 5 sessions are fully observed before the
   decision date. Each block must start at least 60 sessions into the window.
   For each block, take the EWMA forecast of annualised SPY variance at the
   session before the block starts. Also compute the realised annualised SPY
   variance over the block as (sum of the 5 squared daily log returns) * 252 / 5.
   The score is sqrt(realised / forecast).
4. Uncertainty margin m: the 90th percentile of the most recent 126 scores, or
   all available scores if fewer. Use m = max(m, 1). If fewer than 26 scores
   are available, set m = 1.
5. Candidate allocations: SPY weight w on a grid from 0 to 1 in steps of 0.01,
   with SHY weight 1 - w. The portfolio is fully invested and holds no cash.
6. For each candidate, compute the current annualised EWMA portfolio volatility
   sigma_p(w) = sqrt(w' S w * 252). The candidate is admissible if
   m * sigma_p(w) <= 0.12.
7. Choose the admissible candidate with the largest SPY weight. If no candidate
   is admissible (the empty-set case), hold 100% SHY.
8. Rebalance on the last session of each week to the chosen weights.

Implementation notes
* Returns are indexed 0..n-1 within the window. The sample covariance (ddof=1)
  of returns 0..59 is the EWMA matrix at return index 59; the recursion runs
  from index 60 to the last return T. The whole window is recomputed on each
  call, so the result is deterministic.
* Blocks are built backwards from the last observed return T: block k covers
  returns T-5k+1 .. T-5k+5, so the most recent block ends at the decision date
  (its returns are all observed when the decision is made). A block counts only
  if its first return index is >= 60, so its forecast (at the index before the
  block) is the initial matrix or a later update. Blocks with a zero or
  non-finite forecast variance are skipped.
* The 90th percentile uses numpy's linear interpolation.
* With fewer than 61 returns in the window, hold 100% SHY.
* lookback = 700 sessions gives about 128 blocks after the 60-session warm-up.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

INIT_N = 60
LAMBDA = 0.94
ANN = 252.0
BLOCK = 5
MAX_SCORES = 126
MIN_SCORES = 26
PCTL = 90.0
VOL_LIMIT = 0.12
GRID_STEPS = 100


class Strategy(BaseStrategy):
    universe = ["SPY", "SHY"]
    rebalance = "W"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        px = prices[["SPY", "SHY"]].to_numpy(dtype=float)
        rets = np.diff(np.log(px), axis=0)
        n = rets.shape[0]
        if n < INIT_N + 1 or not np.all(np.isfinite(rets)):
            return {"SPY": 0.0, "SHY": 1.0}

        # EWMA covariance path; spy_var[t] = SPY daily variance forecast at return t.
        spy_var = np.full(n, np.nan)
        cov = np.cov(rets[:INIT_N].T, ddof=1)
        spy_var[INIT_N - 1] = cov[0, 0]
        for t in range(INIT_N, n):
            r = rets[t]
            cov = LAMBDA * cov + (1.0 - LAMBDA) * np.outer(r, r)
            spy_var[t] = cov[0, 0]

        # Calibration scores from backward 5-session blocks (most recent first).
        last = n - 1
        scores: list[float] = []
        k = 1
        while len(scores) < MAX_SCORES:
            start = last - BLOCK * k + 1
            if start < INIT_N:
                break
            forecast = spy_var[start - 1] * ANN
            block = rets[start:start + BLOCK, 0]
            realised = float(np.sum(block ** 2)) * ANN / BLOCK
            if math.isfinite(forecast) and forecast > 0.0:
                scores.append(math.sqrt(realised / forecast))
            k += 1

        if len(scores) < MIN_SCORES:
            margin = 1.0
        else:
            margin = max(float(np.percentile(np.array(scores), PCTL)), 1.0)

        # Largest admissible SPY weight on the 0.01 grid.
        best = None
        for i in range(GRID_STEPS, -1, -1):
            w = i / GRID_STEPS
            vec = np.array([w, 1.0 - w])
            var_p = float(vec @ cov @ vec) * ANN
            sigma = math.sqrt(max(var_p, 0.0))
            if math.isfinite(sigma) and margin * sigma <= VOL_LIMIT:
                best = w
                break

        if best is None:
            return {"SPY": 0.0, "SHY": 1.0}
        return {"SPY": float(best), "SHY": float(1.0 - best)}
