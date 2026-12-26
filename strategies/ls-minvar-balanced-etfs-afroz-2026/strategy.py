"""Long-short minimum-variance portfolio of multi-asset ETFs.

Paper: Afroz, F., Shirvani, A., Appiah, N., Rachev, S. T. and Fabozzi, F. J.
(2026), "Revisiting Equity-Bond Diversification under Tail Risk and Structural
Market Change: Evidence from Global ETFs and Model-Implied Option Prices".
arXiv:2611.21897

Rules (meta.json "rules"):
1. The universe is ten ETFs: AOA, AOR, AOM, AOK, GAL, MDIV, IYLD, CVY, RLY and
   GAA.
2. Every session, take the last 505 adjusted closes up to and including the
   decision date, forward-filling any missing price, and compute 504 daily
   simple returns for each ETF.
3. If any of the ten ETFs does not have the full 504 returns, hold no position.
4. Compute the 10 by 10 sample covariance matrix S of those returns
   (denominator 503).
5. Choose weights w that minimise w' S w subject to: the weights sum to 1; each
   weight is between -0.3 and 1.3; and the sum of absolute weights is at most 2
   (equivalently, total short positions are at most 0.5).
6. Use these weights as the target portfolio and rebalance to them every
   session. There is no expected-return input, turnover limit or market-timing
   filter.

Implementation notes
* The quadratic programme is solved with a primal-dual interior-point method in
  numpy, from a fixed strictly feasible start, so it is deterministic.
* The variables are (w, m), where m_i >= max(-w_i, 0) bounds the short part of
  w_i and sum(m) <= 0.5. This expresses the gross limit with linear constraints.
* S is divided by its mean diagonal for numerical conditioning; this does not
  change the solution.
* Solver noise is removed afterwards: weights below 1e-7 in size are set to
  zero, and the long and short sides are rescaled so that the weights sum to 1
  and gross exposure cannot exceed 2 through floating-point error.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["AOA", "AOR", "AOM", "AOK", "GAL", "MDIV", "IYLD", "CVY", "RLY", "GAA"]
N_RETURNS = 504
MIN_WEIGHT = -0.3
MAX_WEIGHT = 1.3
MAX_SHORT = 0.5

MAX_ITER = 200
CENTERING = 0.1
GAP_TOL = 1e-10
GAP_FLOOR = 1e-11
RESIDUAL_TOL = 1e-9
ZERO_TOL = 1e-7
SHORT_MARGIN = 1e-9


def _max_step(value: np.ndarray, step: np.ndarray) -> float:
    """Largest step (at most 1) that keeps ``value`` strictly positive."""
    falling = step < 0.0
    if not falling.any():
        return 1.0
    return min(1.0, 0.99 * float(np.min(-value[falling] / step[falling])))


def _min_variance(cov: np.ndarray) -> np.ndarray:
    """Minimise w' cov w under the budget, position and short limits."""
    n = cov.shape[0]
    eye = np.eye(n)
    zero = np.zeros((n, n))

    # Variables x = (w, m). Minimise 0.5 x'Hx with Ax = 1 and Gx <= h.
    hess = np.block([[2.0 * cov, zero], [zero, zero]])
    a = np.concatenate([np.ones(n), np.zeros(n)])
    g = np.vstack([
        np.hstack([-eye, -eye]),                             # -w - m <= 0
        np.hstack([zero, -eye]),                             # -m <= 0
        np.hstack([-eye, zero]),                             # w >= MIN_WEIGHT
        np.hstack([eye, zero]),                              # w <= MAX_WEIGHT
        np.concatenate([np.zeros(n), np.ones(n)])[None, :],  # sum m <= MAX_SHORT
    ])
    h = np.concatenate([
        np.zeros(n),
        np.zeros(n),
        np.full(n, -MIN_WEIGHT),
        np.full(n, MAX_WEIGHT),
        [MAX_SHORT],
    ])

    # Equal weights with a small short allowance: strictly inside every limit.
    x = np.concatenate([np.full(n, 1.0 / n), np.full(n, 0.2 / n)])
    s = h - g @ x
    z = CENTERING / s
    y = 0.0

    kkt = np.zeros((2 * n + 1, 2 * n + 1))
    kkt[:-1, -1] = a
    kkt[-1, :-1] = a

    for _ in range(MAX_ITER):
        r_dual = hess @ x + a * y + g.T @ z
        r_eq = a @ x - 1.0
        r_ineq = g @ x + s - h
        gap = float(s @ z) / len(s)
        if gap < GAP_TOL and np.max(np.abs(r_dual)) < RESIDUAL_TOL:
            break

        r_comp = s * z - max(CENTERING * gap, GAP_FLOOR)
        kkt[:-1, :-1] = hess + g.T @ (g * (z / s)[:, None])
        rhs = np.concatenate([-r_dual - g.T @ ((z * r_ineq - r_comp) / s), [-r_eq]])
        solution = np.linalg.solve(kkt, rhs)

        dx = solution[:-1]
        dy = float(solution[-1])
        ds = -r_ineq - g @ dx
        dz = (-r_comp - z * ds) / s
        alpha = min(_max_step(s, ds), _max_step(z, dz))

        x = x + alpha * dx
        y = y + alpha * dy
        s = s + alpha * ds
        z = z + alpha * dz

    return x[:n]


def _tidy(w: np.ndarray) -> np.ndarray:
    """Remove solver noise while keeping the budget and gross limits exact."""
    w = np.where(np.abs(w) < ZERO_TOL, 0.0, w)
    longs = np.clip(w, 0.0, None)
    shorts = np.clip(-w, 0.0, None)
    total_short = float(shorts.sum())
    capped_short = min(total_short, MAX_SHORT - SHORT_MARGIN)
    if total_short > 0.0:
        shorts = shorts * (capped_short / total_short)
    longs = longs * ((1.0 + capped_short) / float(longs.sum()))
    return longs - shorts


class Strategy(BaseStrategy):
    universe = list(TICKERS)
    rebalance = "D"
    lookback = N_RETURNS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[self.universe].iloc[-(N_RETURNS + 1):].ffill()
        if len(closes) < N_RETURNS + 1 or closes.isna().to_numpy().any():
            return {}

        values = closes.to_numpy(dtype=float)
        returns = values[1:] / values[:-1] - 1.0
        cov = np.cov(returns, rowvar=False, ddof=1)
        scale = float(np.mean(np.diag(cov)))
        if not np.isfinite(scale) or scale <= 0.0:
            return {}

        w = _tidy(_min_variance(cov / scale))
        return {t: float(w[i]) for i, t in enumerate(self.universe)}
