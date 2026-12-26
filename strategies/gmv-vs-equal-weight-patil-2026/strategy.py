"""Minimum-variance stocks hedged with the equal-weight index.

Paper: Patil, A. and Ansari, M. F. (2026), "Relative Out-of-Sample Performance
and Robustness of Equal-Weight, Global Minimum-Variance and Hierarchical
Risk-Parity Portfolios: Evidence from Point-in-Time NIFTY 100 Constituents",
SSRN. doi:10.2139/ssrn.7686223

Rules (meta.json "rules"):
1. Rebalance on the last session of each month.
2. Eligible stocks are the S&P 500 members on the decision date that have a
   price on each of the last 501 sessions (500 daily returns).
3. Compute simple daily returns over those 500 sessions, subtract each stock's
   mean, and form the sample covariance matrix S (divided by T = 500).
4. Shrink S towards a scaled identity matrix using the Ledoit-Wolf (2004)
   estimator: mu = trace(S)/N; d2 = squared Frobenius norm of (S - mu*I);
   b2 = sum over days t of the squared Frobenius norm of (x_t x_t' - S), divided
   by T^2, capped at d2; delta = b2/d2; the covariance estimate is
   delta*mu*I + (1 - delta)*S.
5. Find the global minimum-variance weights: minimise w' Sigma w subject to all
   weights being non-negative and summing to 1, with no upper cap per stock.
6. Set stock weights below 0.05% to zero and rescale the remaining weights to
   sum to 1. These are the long positions, totalling +100% of NAV.
7. Hold a short position of -100% of NAV in RSP, so the portfolio is
   dollar-neutral with gross exposure of 200%.
8. If fewer than 100 stocks are eligible, hold nothing. Positions are otherwise
   held until the next month-end rebalance.

Implementation notes
* RSP is only the short leg and is never an eligible stock. Stocks with any
  missing price in the 501-session window are dropped (no forward-filling).
* Rule 4 uses the identity
  sum_t ||x_t x_t' - S||_F^2 = sum_t (x_t' x_t)^2 - T * ||S||_F^2.
* Rule 5 is solved with accelerated projected gradient (FISTA) on the simplex:
  start at equal weights, step 1 / (2 * largest eigenvalue of Sigma), stop when
  the largest weight change is below 1e-8 or after 10,000 iterations. The
  momentum is reset when it points uphill, which only speeds up convergence.
* Both legs are scaled by 0.9999 so that floating-point rounding cannot push
  gross exposure above 2.
* The engine's one forced initial decision is not a month-end; the same
  calculation is applied there.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HEDGE = "RSP"
RETURNS = 500
WINDOW = RETURNS + 1
MIN_STOCKS = 100
MIN_WEIGHT = 0.0005
TOLERANCE = 1e-8
MAX_ITERATIONS = 10_000
LEG = 0.9999


def shrunk_covariance(returns: np.ndarray) -> np.ndarray:
    """Ledoit-Wolf (2004) shrinkage of a T x N return matrix to a scaled identity."""
    t, n = returns.shape
    x = returns - returns.mean(axis=0)
    sample = (x.T @ x) / t
    mu = float(np.trace(sample)) / n
    target = mu * np.eye(n)
    d2 = float(((sample - target) ** 2).sum())
    row_norms = (x ** 2).sum(axis=1)
    b2 = (float((row_norms ** 2).sum()) - t * float((sample ** 2).sum())) / t ** 2
    b2 = min(max(b2, 0.0), d2)
    delta = b2 / d2 if d2 > 0.0 else 1.0
    return delta * target + (1.0 - delta) * sample


def project_to_simplex(v: np.ndarray) -> np.ndarray:
    """Euclidean projection onto {w >= 0, sum(w) = 1}."""
    u = np.sort(v)[::-1]
    excess = np.cumsum(u) - 1.0
    counts = np.arange(1, len(v) + 1)
    last = int(np.nonzero(u - excess / counts > 0.0)[0][-1])
    theta = excess[last] / (last + 1)
    return np.maximum(v - theta, 0.0)


def min_variance_weights(sigma: np.ndarray) -> np.ndarray:
    """Long-only global minimum-variance weights."""
    n = sigma.shape[0]
    step = 1.0 / (2.0 * float(np.linalg.eigvalsh(sigma)[-1]))
    w = np.full(n, 1.0 / n)
    y = w
    momentum = 1.0
    for _ in range(MAX_ITERATIONS):
        w_new = project_to_simplex(y - step * 2.0 * (sigma @ y))
        change = w_new - w
        if float(np.abs(change).max()) < TOLERANCE:
            return w_new
        if float((y - w_new) @ change) > 0.0:
            momentum = 1.0
            y = w_new
        else:
            momentum_new = (1.0 + math.sqrt(1.0 + 4.0 * momentum ** 2)) / 2.0
            y = w_new + ((momentum - 1.0) / momentum_new) * change
            momentum = momentum_new
        w = w_new
    return w


class Strategy(BaseStrategy):
    universe = ["SP500", "RSP"]
    rebalance = "M"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < WINDOW:
            return {}
        window = prices.iloc[-WINDOW:]
        complete = window.notna().all(axis=0)
        stocks = sorted(t for t in window.columns if t != HEDGE and bool(complete[t]))
        if len(stocks) < MIN_STOCKS:
            return {}

        closes = window[stocks].to_numpy(dtype=float)
        returns = closes[1:] / closes[:-1] - 1.0
        w = min_variance_weights(shrunk_covariance(returns))
        w = np.where(w < MIN_WEIGHT, 0.0, w)
        w = w / w.sum()

        target = {t: float(x) * LEG for t, x in zip(stocks, w) if x > 0.0}
        target[HEDGE] = -LEG
        return target
