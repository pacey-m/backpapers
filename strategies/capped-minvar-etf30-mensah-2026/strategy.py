"""Turnover-capped minimum-variance portfolio of multi-asset ETFs.

Paper: Mensah, A. A., Jaffri, A. M., Appiah, N., Lindquist, W. B., Rachev, S. T.
and Fabozzi, F. J. (2026), "Dynamic Scenario-Based Portfolio Optimization for
Multi-Asset ETFs", arXiv:2611.16540.

Rules (meta.json "rules"):
1. Universe: the 27 ETFs listed in instruments. Rebalance on every session (D).
2. Let N = 27. Keep a stored target weight vector w_prev, initialised to equal
   weight 1/N on the first decision date.
3. On each decision date, compute one-session arithmetic returns from adjusted
   closes over the most recent 504 returns (505 closes, ending today). Use only
   dates where all 27 ETFs have prices.
4. Estimate the sample covariance matrix S of these 504 daily returns
   (unbiased, divide by 503).
5. Compute the unconstrained-by-turnover long-only minimum-variance weights
   w_star: minimise w' S w subject to sum(w) = 1 and 0 <= w_i <= 1. Solve by
   projected gradient descent onto the probability simplex, starting from w_prev.
6. Target-adjustment cap: delta = 1 / (N * 252). Compute
   tau = 0.5 * sum(|w_star - w_prev|).
7. If tau <= delta, the new target is w_star. Otherwise the new target is
   w_prev + (delta / tau) * (w_star - w_prev), a step of exactly delta along the
   line toward w_star.
8. Return the new target as weights (fully invested, long-only, gross exposure
   1; no cash). Store it as w_prev for the next decision.
9. Every day the engine trades the drifted holdings back to the new target, so
   implementation turnover is driven mostly by price drift rather than by
   target changes.

Implementation notes
* The contract forbids state on ``self``, so w_prev is read from
  ``ctx.holdings``. With daily decisions, the previous decision's target is
  traded at the close of t, so the holdings at the close of t are exactly the
  previous target (up to the tiny NAV effect of trading costs). They are
  renormalised to sum to 1. Tickers not held count as 0. If nothing is held
  (the first decision), w_prev is equal weight 1/N.
* Before 505 complete closes are available the strategy returns equal weight,
  so the first full decision starts from w_prev = 1/N, as the rules require.
* Projected gradient descent: 500 fixed iterations, step 1 / (largest
  eigenvalue of 2S), gradient 2 S w, sort-based Euclidean projection onto the
  simplex, warm-started from w_prev every day. This is deterministic.
* After the capped step, tiny negatives (numerical noise) are clipped to 0 and
  the vector is renormalised to sum to 1.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_CLOSES = 505          # 504 returns
PERIODS_PER_YEAR = 252
PGD_ITERATIONS = 500
UNIVERSE = [
    "VT", "VTI", "ACWI", "ACWX", "SUSA", "ROUS", "IYG", "BND", "FPE", "BYLD",
    "GAL", "MDIV", "AOM", "AOR", "INKM", "ALTY", "IYLD", "CVY", "PDBC", "QAI",
    "HDG", "MNA", "RLY", "SRET", "YYY", "GAA", "GMOM",
]


def _project_simplex(v: np.ndarray) -> np.ndarray:
    """Euclidean projection onto {w : w >= 0, sum(w) = 1} (sort-based)."""
    n = v.size
    u = np.sort(v)[::-1]
    css = np.cumsum(u) - 1.0
    idx = np.arange(1, n + 1)
    cond = u - css / idx > 0
    rho = int(np.nonzero(cond)[0][-1])
    theta = css[rho] / (rho + 1)
    return np.maximum(v - theta, 0.0)


def _min_variance(cov: np.ndarray, start: np.ndarray) -> np.ndarray:
    """Long-only minimum-variance weights by projected gradient descent."""
    lipschitz = float(np.linalg.eigvalsh(2.0 * cov).max())
    if not np.isfinite(lipschitz) or lipschitz <= 0.0:
        return start.copy()
    step = 1.0 / lipschitz
    w = _project_simplex(start)
    for _ in range(PGD_ITERATIONS):
        w = _project_simplex(w - step * (2.0 * cov @ w))
    return w


class Strategy(BaseStrategy):
    universe = list(UNIVERSE)
    rebalance = "D"
    lookback = N_CLOSES

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        n = len(self.universe)
        equal = np.full(n, 1.0 / n)

        closes = prices[self.universe].dropna(how="any")
        if len(closes) < N_CLOSES:
            return {t: float(1.0 / n) for t in self.universe}
        closes = closes.iloc[-N_CLOSES:]
        returns = closes.pct_change().iloc[1:].to_numpy(dtype=float)
        if not np.isfinite(returns).all():
            return {t: float(1.0 / n) for t in self.universe}
        cov = np.cov(returns, rowvar=False, ddof=1)

        # w_prev = previous target, read from the holdings at the close of t.
        held = np.array([float(ctx.holdings.get(t, 0.0)) for t in self.universe])
        held = np.where(np.isfinite(held), np.maximum(held, 0.0), 0.0)
        w_prev = held / held.sum() if held.sum() > 0.0 else equal

        w_star = _min_variance(cov, w_prev)

        delta = 1.0 / (n * PERIODS_PER_YEAR)
        tau = 0.5 * float(np.abs(w_star - w_prev).sum())
        if tau <= delta:
            target = w_star
        else:
            target = w_prev + (delta / tau) * (w_star - w_prev)

        target = np.where(target < 0.0, 0.0, target)
        total = float(target.sum())
        target = target / total if total > 0.0 else equal

        return {t: float(w) for t, w in zip(self.universe, target)}
