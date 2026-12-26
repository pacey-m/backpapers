"""Minimum variance from composite realized kernels, market-hedged.

Paper: Lunde, A., Shephard, N. and Sheppard, K. K. (2016), "Econometric Analysis
of Vast Covariance Matrices Using Composite Realized Kernels and Their
Application to Portfolio Choice", Journal of Business and Economic Statistics.
doi:10.1080/07350015.2015.1064432

Rules (meta.json "rules"):
1. Universe: the nine sector ETFs XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV and
   XLY, plus SPY, which is used in the covariance estimate and as the hedge. Use
   5-minute bars from regular trading hours.
2. Decide once a day at the close ("close"); the orders fill at the next
   session's open.
3. For each session and each of the ten ETFs, compute 5-minute log returns. The
   first return of the day is from the first bar's open to its close; each later
   one is from the previous bar's close to the current bar's close. Overnight
   returns are not used. Use only the bar times available for all ten ETFs,
   filling a missing bar with the last earlier close of that day (zero return).
4. Kernel estimator for two return series x and y with bandwidth H:
   RK(x,y) = sum_j x_j*y_j + sum over h=1..H of k(h/(H+1)) *
   [sum_j x_j*y_(j-h) + sum_j y_j*x_(j-h)], with all sums within one session.
   k is the Parzen kernel: k(z) = 1 - 6z^2 + 6z^3 for 0 <= z <= 0.5 and
   2(1-z)^3 for 0.5 < z <= 1.
5. Variances: for each ETF and session, v_i = RK(x_i,x_i) with H = 1.
6. Correlations: for each pair and session, compute RK(x_i,x_i), RK(x_j,x_j) and
   RK(x_i,x_j) with H = 2, and set
   rho_ij = RK(x_i,x_j) / sqrt(RK(x_i,x_i)*RK(x_j,x_j)), clipped to [-1, 1].
   The diagonal of the correlation matrix is 1.
7. Composite covariance of the session: S_ij = rho_ij * sqrt(v_i * v_j).
8. Forecast: the simple average of S over the last 5 sessions, including the
   current one. If the smallest eigenvalue of the 10x10 matrix is below 1e-8
   times its largest, raise all eigenvalues below that floor up to it and
   rebuild the matrix.
9. Sector weights w: minimise w' S_sectors w over the nine sector ETFs, subject
   to the weights summing to 1 and every weight being at least 0.
10. Market hedge: beta = (w' S_sectors,SPY) / S_SPY,SPY, clipped to [0, 1]. The
    SPY weight is -beta. Sector weights are not rescaled, so gross exposure is
    1 + beta, at most 2.
11. Trade to the new weights every day. If fewer than 5 valid sessions are
    available, hold nothing.

Implementation notes
* Common bar grid (rule 3): a session's grid starts at the first bar time by
  which all ten ETFs have traded that day. From there, a missing bar takes that
  ETF's last earlier close of the day. The first return on the grid runs from
  the ETF's first open of the day to its close at the first grid time.
* A session is valid if it has at least 20 returns on the grid and every ETF has
  a positive, finite variance (both bandwidths). Early-close days therefore
  count. Invalid sessions are skipped and the last 5 valid ones are used.
* lookback = 700 bars is about nine full sessions. When the window is full, its
  oldest day may be cut off, so that day is not used.
* The long-only minimum-variance problem is solved exactly with a primal
  active-set method, starting from equal weights, on the covariance scaled by
  1e4. Weights below 1e-6 are set to zero and the rest rescaled to sum to 1.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SECTORS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
HEDGE = "SPY"
TICKERS = SECTORS + [HEDGE]

VARIANCE_BANDWIDTH = 1
CORRELATION_BANDWIDTH = 2
SESSIONS = 5
MIN_RETURNS = 20
EIGEN_FLOOR = 1e-8
SCALE = 1e4
MIN_WEIGHT = 1e-6
MAX_GROSS = 2.0
SOLVER_ITERATIONS = 100
SOLVER_TOL = 1e-10


def _parzen(z: float) -> float:
    if z <= 0.5:
        return 1.0 - 6.0 * z ** 2 + 6.0 * z ** 3
    return 2.0 * (1.0 - z) ** 3


def _realized_kernel(returns: np.ndarray, bandwidth: int) -> np.ndarray:
    """Matrix of RK(x_i, x_j) for one session (rows are bars, columns ETFs)."""
    total = returns.T @ returns
    for h in range(1, bandwidth + 1):
        lagged = returns[h:].T @ returns[:-h]
        total = total + _parzen(h / (bandwidth + 1)) * (lagged + lagged.T)
    return total


def _session_returns(opens: np.ndarray, closes: np.ndarray) -> np.ndarray | None:
    """5-minute log returns of one session on the common grid, or None."""
    valid_closes = pd.DataFrame(np.where(closes > 0.0, closes, np.nan))
    filled = valid_closes.ffill().to_numpy()
    complete = np.isfinite(filled).all(axis=1)
    if not complete.any():
        return None
    grid = filled[int(np.argmax(complete)):]
    if len(grid) < MIN_RETURNS:
        return None

    valid_opens = pd.DataFrame(np.where(opens > 0.0, opens, np.nan))
    first_open = valid_opens.bfill().to_numpy()[0]
    if not np.isfinite(first_open).all():
        return None

    log_close = np.log(grid)
    previous = np.vstack([np.log(first_open), log_close[:-1]])
    return log_close - previous


def _session_covariance(opens: np.ndarray, closes: np.ndarray) -> np.ndarray | None:
    """Composite realized kernel covariance of one session, or None if invalid."""
    returns = _session_returns(opens, closes)
    if returns is None:
        return None

    variance = np.diag(_realized_kernel(returns, VARIANCE_BANDWIDTH))
    kernel = _realized_kernel(returns, CORRELATION_BANDWIDTH)
    own = np.diag(kernel)
    for values in (variance, own):
        if not (np.isfinite(values).all() and (values > 0.0).all()):
            return None

    rho = np.clip(kernel / np.sqrt(np.outer(own, own)), -1.0, 1.0)
    np.fill_diagonal(rho, 1.0)
    return rho * np.sqrt(np.outer(variance, variance))


def _floor_eigenvalues(cov: np.ndarray) -> np.ndarray:
    values, vectors = np.linalg.eigh(cov)
    floor = EIGEN_FLOOR * values[-1]
    if values[0] >= floor:
        return cov
    rebuilt = (vectors * np.maximum(values, floor)) @ vectors.T
    return (rebuilt + rebuilt.T) / 2.0


def _min_variance(cov: np.ndarray) -> np.ndarray:
    """Long-only, fully invested minimum-variance weights (active-set method)."""
    n = len(cov)
    w = np.full(n, 1.0 / n)
    free = np.ones(n, dtype=bool)
    for _ in range(SOLVER_ITERATIONS):
        idx = np.flatnonzero(free)
        z = np.linalg.solve(cov[np.ix_(idx, idx)], np.ones(len(idx)))
        target = np.zeros(n)
        target[idx] = z / z.sum()
        blocking = idx[target[idx] < 0.0]
        if blocking.size == 0:
            w = target
            gradient = cov @ w
            level = float(w @ gradient)
            outside = np.flatnonzero(~free)
            if outside.size == 0:
                break
            best = outside[np.argmin(gradient[outside])]
            if gradient[best] >= level * (1.0 - SOLVER_TOL):
                break
            free[best] = True
        else:
            steps = w[blocking] / (w[blocking] - target[blocking])
            first = int(np.argmin(steps))
            w = w + steps[first] * (target - w)
            w[blocking[first]] = 0.0
            free[blocking[first]] = False

    w = np.where(w < MIN_WEIGHT, 0.0, w)
    return w / w.sum()


class Strategy(BaseStrategy):
    universe = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY", "SPY"]
    rebalance = "I"
    decision_times = ["close"]
    bar = "5Min"
    fields = ["open", "close"]
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        opens = prices["open"][TICKERS]
        closes = prices["close"][TICKERS]
        days = prices.index.normalize()
        sessions = days.unique()
        if len(prices) >= self.lookback:
            sessions = sessions[1:]

        covariances: list[np.ndarray] = []
        for day in sessions[::-1]:
            mask = days == day
            cov = _session_covariance(
                opens.loc[mask].to_numpy(dtype=float),
                closes.loc[mask].to_numpy(dtype=float),
            )
            if cov is not None:
                covariances.append(cov)
            if len(covariances) == SESSIONS:
                break
        if len(covariances) < SESSIONS:
            return {}

        forecast = _floor_eigenvalues(sum(covariances) / SESSIONS) * SCALE
        n = len(SECTORS)
        sector_weights = _min_variance(forecast[:n, :n])

        beta = float(sector_weights @ forecast[:n, n]) / float(forecast[n, n])
        if not math.isfinite(beta):
            return {}
        beta = min(max(beta, 0.0), 1.0, MAX_GROSS - float(sector_weights.sum()))

        target = {t: float(w) for t, w in zip(SECTORS, sector_weights)}
        target[HEDGE] = -beta
        return target
