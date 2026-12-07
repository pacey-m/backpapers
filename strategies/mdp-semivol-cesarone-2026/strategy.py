"""Most-diversified portfolio under downside semideviation (S&P 500).

Paper: Cesarone, F., Corradini, M. and Giunta, N. (2026), "Semivariance and
Semivolatility in Portfolio Selection: A Unified Framework for Downside-Risk
Portfolio Models", arXiv:2611.32638.

Rules (meta.json "rules"):
1. Rebalance on the last session of each month.
2. Universe: the S&P 500 members on the decision date that have a valid
   adjusted close on each of the last 501 sessions, up to and including the
   decision date. Drop any stock with a missing price in that window.
3. Compute daily simple returns over the last 500 sessions. This gives a
   matrix R with T=500 rows (days) and n columns (stocks).
4. For each stock i, compute its below-zero semideviation
   s_i = sqrt( (1/T) * sum_t min(R[t,i], 0)^2 ). Drop stocks with s_i equal to 0.
5. For a weight vector y >= 0, define the portfolio semideviation
   rho(y) = sqrt( (1/T) * sum_t min((R y)[t], 0)^2 ).
6. Find the most-diversified portfolio, which maximises the diversification
   ratio DR(x) = s'x / rho(x) over long-only, fully invested weights x
   (x >= 0, sum x = 1). There is no expected-return constraint and no cap on
   individual weights.
7. Solve it in its equivalent convex form: minimise rho(y) subject to s'y = 1
   and y >= 0. Substitute z_i = s_i * y_i, so that z lies on the unit simplex.
   Minimise f(z) = rho(z / s) over the simplex by projected gradient descent
   with backtracking line search, starting from z_i = 1/n (the
   inverse-semideviation portfolio).
8. The gradient is df/dz_i = -(1/T) * sum_t R[t,i] * max(-(R y)[t], 0)
   / (rho(y) * s_i), with y = z / s. Use the Euclidean (sort-based) projection
   onto the simplex. Stop when the relative improvement in f is below 1e-10,
   or after 3000 iterations.
9. Final weights: x = y / sum(y). Set weights below 1e-6 to zero and
   renormalise so they sum to 1.
10. If the optimisation fails (non-finite values, or rho = 0), use equal
    weights across the eligible stocks instead.
11. Hold the resulting long-only weights, which sum to 100% of NAV, until the
    next month-end. No cash, no shorts, no leverage.

Implementation notes
* lookback = 501 sessions (500 returns). If the window has fewer than 501
  rows, no portfolio is held ({}), as the extraction notes suggest.
* "Valid adjusted close" = a finite, positive price.
* Line search: from the current step, halve it until f strictly decreases
  (at most 60 halvings); the accepted step times 2 is the next initial step.
  The first step is 1 / (n * max|gradient|). If no decreasing step is found,
  the solver has converged and stops.
* Columns are sorted by ticker so the result is deterministic.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW_PRICES = 501
MAX_ITER = 3000
REL_TOL = 1e-10
MAX_HALVINGS = 60
MIN_WEIGHT = 1e-6


def _project_simplex(v: np.ndarray) -> np.ndarray:
    """Euclidean projection onto {z >= 0, sum z = 1} (sort-based)."""
    u = np.sort(v)[::-1]
    css = np.cumsum(u)
    j = np.arange(1, len(v) + 1)
    cond = u - (css - 1.0) / j > 0
    r = int(np.nonzero(cond)[0][-1])
    theta = (css[r] - 1.0) / (r + 1)
    return np.maximum(v - theta, 0.0)


def _solve(R: np.ndarray, s: np.ndarray) -> np.ndarray | None:
    """Return long-only weights summing to 1, or None if the solver fails."""
    T, n = R.shape

    def evaluate(z: np.ndarray) -> tuple[float, np.ndarray]:
        neg = np.maximum(-(R @ (z / s)), 0.0)
        return float(np.sqrt(np.mean(neg ** 2))), neg

    z = np.full(n, 1.0 / n)
    f, neg = evaluate(z)
    step = None
    for _ in range(MAX_ITER):
        if not np.isfinite(f) or f <= 0.0:
            return None
        g = -(R.T @ neg) / T / (f * s)
        if not np.all(np.isfinite(g)):
            return None
        if step is None:
            gmax = float(np.max(np.abs(g)))
            if gmax <= 0.0:
                break
            step = 1.0 / (n * gmax)
        st = step
        accepted = False
        for _ in range(MAX_HALVINGS):
            z_new = _project_simplex(z - st * g)
            f_new, neg_new = evaluate(z_new)
            if np.isfinite(f_new) and f_new < f:
                accepted = True
                break
            st /= 2.0
        if not accepted:
            break
        improvement = (f - f_new) / f
        z, f, neg = z_new, f_new, neg_new
        step = st * 2.0
        if improvement < REL_TOL:
            break

    if not np.isfinite(f) or f <= 0.0:
        return None
    y = z / s
    total = float(y.sum())
    if not np.isfinite(total) or total <= 0.0:
        return None
    x = y / total
    x = np.where(x < MIN_WEIGHT, 0.0, x)
    total = float(x.sum())
    if not np.all(np.isfinite(x)) or total <= 0.0:
        return None
    return x / total


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = WINDOW_PRICES

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < WINDOW_PRICES:
            return {}
        window = prices.iloc[-WINDOW_PRICES:]
        window = window[sorted(window.columns)]
        valid = (window.notna() & np.isfinite(window) & (window > 0)).all()
        window = window.loc[:, valid]
        if window.shape[1] == 0:
            return {}

        R_df = window.pct_change().iloc[1:]
        R_all = R_df.to_numpy(dtype=float)
        s_all = np.sqrt(np.mean(np.minimum(R_all, 0.0) ** 2, axis=0))
        keep = np.isfinite(s_all) & (s_all > 0.0)
        tickers = [t for t, k in zip(R_df.columns, keep) if k]
        if not tickers:
            return {}
        R = R_all[:, keep]
        s = s_all[keep]

        x = _solve(R, s)
        if x is None:
            w = 1.0 / len(tickers)
            return {t: float(w) for t in tickers}
        return {t: float(w) for t, w in zip(tickers, x) if w > 0.0}
