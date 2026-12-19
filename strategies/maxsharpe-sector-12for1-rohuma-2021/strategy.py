"""Rolling 12-month max-Sharpe sector allocation (12-for-1).

Paper: Rohuma, H. N. (2021), "Application of Tactical Sector Allocation to
Develop Optimal Forward-looking Sector Allocation Strategies for a
Conventional Portfolio in Bursa Malaysia", International Journal of Business
and Social Science 12(6). doi:10.30845/ijbss.v12n6p5

Rules (meta.json "rules"):
1. At each month-end, take the last 252 daily simple returns of each of the
   9 sector ETFs.
2. Compute the mean daily return vector and the covariance matrix over that
   window.
3. Find the long-only weights (each >= 0, sum = 1, each <= 0.40) that maximise
   mean(w)/sqrt(w'Σw), the in-sample Sharpe ratio. Use a deterministic method,
   for example projected gradient ascent from equal weights with a fixed
   iteration count, or minimising variance subject to a mean-return constraint.
4. If no sector has a positive mean return in the window, hold 100% cash
   (all weights 0).
5. Set the target weights to the optimal weights and hold them until the next
   month-end. The remainder, if any, stays in cash.
6. This is the 12-for-1 version: a 12-month estimation window and a 1-month
   holding period. The strategy is long-only and mostly in equities, and is
   rarely in cash.

Implementation notes
* Optimiser: projected gradient ascent on the Sharpe ratio, starting from equal
  weights, with a backtracking step size and at most MAX_ITER iterations. Each
  step is projected onto the capped simplex {0 <= w <= 0.40, sum w = 1} by
  bisection on the shift tau in clip(v - tau, 0, 0.40). Everything is
  deterministic (no random starts). The Sharpe ratio is quasi-concave where the
  mean is positive, so the ascent reaches the constrained maximum.
* Risk-free rate is zero. The covariance uses the sample estimator (ddof = 1).
* If the optimiser gives a non-finite result or does worse than equal weights,
  equal weights are used (extraction-step fallback).
* If fewer than 252 returns are available for every ETF, the decision is
  skipped (returns None, positions unchanged).
* Rule 4 is read literally: cash only when no sector has a positive mean
  return; otherwise the optimiser's fully invested weights are held.
* The engine's one forced first decision (not a month-end) uses the latest
  252 returns in the same way.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252
CAP = 0.40
MAX_ITER = 500
BISECT_ITER = 100


def _project_capped_simplex(v: np.ndarray, cap: float) -> np.ndarray:
    """Euclidean projection of v onto {0 <= w <= cap, sum w = 1}."""
    lo = float(v.min()) - cap
    hi = float(v.max())
    for _ in range(BISECT_ITER):
        tau = 0.5 * (lo + hi)
        total = float(np.clip(v - tau, 0.0, cap).sum())
        if total > 1.0:
            lo = tau
        else:
            hi = tau
    return np.clip(v - 0.5 * (lo + hi), 0.0, cap)


def _sharpe(w: np.ndarray, mu: np.ndarray, cov: np.ndarray) -> float:
    var = float(w @ cov @ w)
    if not var > 0.0:
        return -math.inf
    return float(mu @ w) / math.sqrt(var)


def _max_sharpe(mu: np.ndarray, cov: np.ndarray) -> np.ndarray:
    n = len(mu)
    w = np.full(n, 1.0 / n)
    s = _sharpe(w, mu, cov)
    if not math.isfinite(s):
        return w
    step = 0.1
    for _ in range(MAX_ITER):
        sd = math.sqrt(float(w @ cov @ w))
        m = float(mu @ w)
        grad = mu / sd - m * (cov @ w) / sd ** 3
        gmax = float(np.abs(grad).max())
        if not gmax > 0.0 or not math.isfinite(gmax):
            break
        direction = grad / gmax
        improved = False
        while step > 1e-10:
            cand = _project_capped_simplex(w + step * direction, CAP)
            sc = _sharpe(cand, mu, cov)
            if sc > s + 1e-15:
                w, s = cand, sc
                step = min(step * 2.0, 0.5)
                improved = True
                break
            step *= 0.5
        if not improved:
            break
    return w


class Strategy(BaseStrategy):
    universe = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        px = prices[self.universe]
        rets = px.pct_change().iloc[1:].iloc[-WINDOW:]
        if len(rets) < WINDOW or rets.isna().any().any():
            return None

        data = rets.to_numpy(dtype=float)
        mu = data.mean(axis=0)
        cov = np.cov(data, rowvar=False, ddof=1)

        if not (mu > 0.0).any():
            return {t: 0.0 for t in self.universe}

        n = len(self.universe)
        equal = np.full(n, 1.0 / n)
        w = _max_sharpe(mu, cov)
        if (not np.all(np.isfinite(w))
                or _sharpe(w, mu, cov) < _sharpe(equal, mu, cov)):
            w = equal

        return {t: float(max(w[i], 0.0)) for i, t in enumerate(self.universe)}
