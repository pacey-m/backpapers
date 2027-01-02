"""Minimal average drawdown portfolio of S&P 500 stocks with limited shorting.

Paper: Valle, C. A. and Beasley, J. E. (2019), "A nonlinear optimisation model for
constructing minimal drawdown portfolios", arXiv:1908.08684.

Rules (meta.json "rules"):
1. Eligible stocks on a rebalance date are the S&P 500 members on that date that
   have a closing price on each of the last 30 sessions, including the decision
   date (the full-history requirement is our choice).
2. Rebalance every 10 trading sessions, counted from the first session of the
   price data so that the schedule is fixed (the anchor is our choice). On all
   other sessions return no change.
3. The estimation window is the last 30 daily closes, t = 1..30, with t = 30 the
   decision date. For a portfolio with value weights w_i at the decision close,
   its value on day t, relative to day 30, is P_t = sum_i w_i * V_it / V_i30,
   that is, the same number of units of each stock held through the whole window.
4. For each t, M_t is the highest P on days max(1, t-20) to t (a 20-day lookback
   plus the current day), and the drawdown is d_t = 100 * (M_t - P_t) / M_t.
5. Choose the weights that minimise the average of d_t over the 30 days of the
   window.
6. Constraints: each weight is w_i = long_i - short_i, with long_i and short_i
   each between 0 and 0.10; the long weights sum to at most 1.10; the short
   weights sum to at most 0.10; the net weights sum to 1; P_t is never negative.
   The portfolio is therefore 100% net long with gross exposure of at most 120%.
7. Solve by successive linear programming (our choice of method). First minimise
   the sum over t of (M_t - P_t), with M_t a variable constrained to be at least
   every P in its lookback window. If the resulting average drawdown is above
   zero, re-solve maximising the sum over t of (P_t / m_t - p_t * M_t / m_t^2),
   where p_t and m_t are the P_t and M_t of the previous solution. Repeat while
   the true average drawdown falls by more than 1e-6 percentage points, at most
   10 times, and keep the best solution.
8. Where several portfolios reach the same minimum (common when a portfolio that
   never falls in the window exists), hold the basic (vertex) solution returned
   by a deterministic simplex method with stocks ordered alphabetically by
   ticker, with no secondary objective (our choice).
9. Set the target weights to the solution's net weights, with zero for every
   other stock, and hold the positions unchanged until the next rebalance.

Implementation notes
* ``expanding = True``, so ``len(prices)`` is the number of sessions since the
  price data begins. A session is a rebalance date when that count is a multiple
  of 10.
* The LP uses D_t = M_t - P_t >= 0 in place of M_t (the same problem). For
  t <= 21 the window starts at day 1, so D_t >= D_(t-1) + P_(t-1) - P_t is
  enough. For t >= 22 every D_t >= P_tau - P_t in the window is written out.
* The solver is a bounded-variable revised simplex in two phases. It uses
  Dantzig pricing (ties: lowest column), and Bland's rule after a long run of
  degenerate pivots. It starts cold at every rebalance. The re-solves within a
  rebalance start from the previous basis, which is still feasible.
* The first LP stops as soon as its objective reaches zero, its lower bound.
* The true average drawdown is computed from P, not from the LP variables. An
  average of at most 1e-8 percentage points counts as zero.
* If the solver fails or returns an infeasible point, nothing is changed.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 30
PEAK_LOOKBACK = 20
REBALANCE_EVERY = 10
NAME_CAP = 0.10
LONG_CAP = 1.10
SHORT_CAP = 0.10
MAX_RESOLVES = 10
MIN_IMPROVEMENT = 1e-6   # percentage points of average drawdown
ZERO_DRAWDOWN = 1e-8     # percentage points
MIN_WEIGHT = 1e-8

TOL = 1e-9
FEASIBILITY_TOL = 1e-7
DEGENERATE_RUN = 100
REFACTOR_EVERY = 60
MAX_PIVOTS = 20000


def _basic_point(a: np.ndarray, b: np.ndarray, upper: np.ndarray,
                 basis: np.ndarray, at_upper: np.ndarray) -> np.ndarray:
    """The full solution vector of a basis (all lower bounds are zero)."""
    x = np.where(at_upper, upper, 0.0)
    x[basis] = 0.0
    x[basis] = np.linalg.solve(a[:, basis], b - a @ x)
    return x


def _simplex(a: np.ndarray, b: np.ndarray, cost: np.ndarray, upper: np.ndarray,
             basis: np.ndarray, at_upper: np.ndarray, stop_at: float | None) -> np.ndarray | None:
    """Minimise cost @ x with a @ x = b and 0 <= x <= upper, from a feasible basis.

    ``basis`` and ``at_upper`` are updated in place. Returns None on failure.
    """
    degenerate = 0
    inverse = np.linalg.inv(a[:, basis])
    values = _basic_point(a, b, upper, basis, at_upper)[basis]
    for pivot in range(MAX_PIVOTS):
        if pivot and pivot % REFACTOR_EVERY == 0:
            inverse = np.linalg.inv(a[:, basis])
            values = _basic_point(a, b, upper, basis, at_upper)[basis]
        if stop_at is not None:
            current = np.where(at_upper, upper, 0.0)
            current[basis] = values
            if float(cost @ current) <= stop_at:
                break
        reduced = cost - (cost[basis] @ inverse) @ a
        gain = np.where(at_upper, reduced, -reduced)
        gain[basis] = 0.0
        gain[upper <= 0.0] = 0.0
        eligible = np.flatnonzero(gain > TOL)
        if eligible.size == 0:
            break
        bland = degenerate > DEGENERATE_RUN
        entering = int(eligible[0] if bland else eligible[np.argmax(gain[eligible])])
        sign = -1.0 if at_upper[entering] else 1.0
        column = inverse @ a[:, entering]
        delta = sign * column  # basic values move by -step * delta
        bounds = upper[basis]
        falling = delta > TOL
        rising = (delta < -TOL) & np.isfinite(bounds)
        ratios = np.full(len(basis), np.inf)
        ratios[falling] = np.maximum(values[falling], 0.0) / delta[falling]
        ratios[rising] = np.maximum(bounds[rising] - values[rising], 0.0) / -delta[rising]
        step = float(ratios.min())
        if upper[entering] <= step:
            # The entering variable reaches its other bound first.
            if not np.isfinite(upper[entering]):
                return None
            step = float(upper[entering])
            values = values - step * delta
            at_upper[entering] = not at_upper[entering]
        else:
            ties = np.flatnonzero(ratios <= step + TOL)
            row = int(ties[np.argmin(basis[ties])] if bland else ties[np.argmax(np.abs(delta[ties]))])
            start = float(upper[entering]) if at_upper[entering] else 0.0
            values = values - step * delta
            values[row] = start + sign * step
            at_upper[basis[row]] = bool(delta[row] < 0.0)
            at_upper[entering] = False
            basis[row] = entering
            pivot_row = inverse[row] / column[row]
            inverse -= np.outer(column, pivot_row)
            inverse[row] = pivot_row
        degenerate = degenerate + 1 if step <= TOL else 0
    else:
        return None

    x = _basic_point(a, b, upper, basis, at_upper)
    if x.min() < -FEASIBILITY_TOL or np.any(x > upper + FEASIBILITY_TOL):
        return None
    if np.abs(a @ x - b).max() > FEASIBILITY_TOL:
        return None
    return x


def _path_rows() -> tuple[np.ndarray, np.ndarray]:
    """Coefficients on P and D of the rows "p @ P + d @ D <= 0"."""
    rows: list[tuple[np.ndarray, np.ndarray]] = []
    unit = np.eye(WINDOW)
    zero = np.zeros(WINDOW)
    # Days 2..21: running maximum from day 1.
    for t in range(1, PEAK_LOOKBACK + 1):
        rows.append((unit[t - 1] - unit[t], unit[t - 1] - unit[t]))
    # Days 22..30: every earlier day in the lookback window.
    for t in range(PEAK_LOOKBACK + 1, WINDOW):
        for tau in range(t - PEAK_LOOKBACK, t):
            rows.append((unit[tau] - unit[t], -unit[t]))
    # P_t >= 0 (day 30 equals the net weight, which is 1).
    for t in range(WINDOW - 1):
        rows.append((-unit[t], zero))
    return np.array([p for p, _ in rows]), np.array([d for _, d in rows])


def _peaks(path: np.ndarray) -> np.ndarray:
    return np.array([path[max(0, t - PEAK_LOOKBACK): t + 1].max() for t in range(len(path))])


def _min_drawdown_weights(relative: np.ndarray) -> np.ndarray | None:
    """Net weights for ``relative`` = V_it / V_i30 (days x stocks), or None on failure."""
    n = relative.shape[1]
    on_path, on_drawdown = _path_rows()
    path_count = len(on_path)
    m = path_count + 3  # plus the long cap, the short cap and the budget
    slack_start = 2 * n + WINDOW
    size = slack_start + m  # m - 1 slacks and one artificial variable

    a = np.zeros((m, size))
    stock_part = on_path @ relative
    a[:path_count, :n] = stock_part
    a[:path_count, n:2 * n] = -stock_part
    a[:path_count, 2 * n:slack_start] = on_drawdown
    a[path_count, :n] = 1.0
    a[path_count + 1, n:2 * n] = 1.0
    a[path_count + 2, :n] = 1.0
    a[path_count + 2, n:2 * n] = -1.0
    a[:, slack_start:] = np.eye(m)  # the last column is the budget row's artificial

    b = np.zeros(m)
    b[path_count] = LONG_CAP
    b[path_count + 1] = SHORT_CAP
    b[path_count + 2] = 1.0

    upper = np.full(size, np.inf)
    upper[:2 * n] = NAME_CAP
    basis = np.arange(slack_start, size)
    at_upper = np.zeros(size, dtype=bool)

    # Phase 1: drive the artificial variable to zero, then fix it there.
    cost = np.zeros(size)
    cost[-1] = 1.0
    x = _simplex(a, b, cost, upper, basis, at_upper, TOL)
    if x is None or x[-1] > FEASIBILITY_TOL:
        return None
    upper[-1] = 0.0
    at_upper[-1] = False

    # Phase 2: successive linear programmes. With p = m = 1 the first one
    # minimises the sum of (M_t - P_t).
    p = np.ones(WINDOW)
    peaks = np.ones(WINDOW)
    best_weights: np.ndarray | None = None
    best_average = np.inf
    previous = np.inf
    for iteration in range(1 + MAX_RESOLVES):
        # Minimise sum(p * M / m^2 - P / m), written in P and D = M - P.
        path_gain = (peaks - p) / peaks ** 2
        long_cost = -(path_gain @ (relative - 1.0))
        cost = np.zeros(size)
        cost[:n] = long_cost
        cost[n:2 * n] = -long_cost
        cost[2 * n:slack_start] = p / peaks ** 2
        x = _simplex(a, b, cost, upper, basis, at_upper, TOL if iteration == 0 else None)
        if x is None:
            return None
        net = np.clip(x[:n], 0.0, NAME_CAP) - np.clip(x[n:2 * n], 0.0, NAME_CAP)
        p = np.maximum(relative @ net, 0.0)
        peaks = _peaks(p)
        if peaks.min() <= 0.0:
            return None
        average = float(np.mean(100.0 * (peaks - p) / peaks))
        if average < best_average:
            best_weights, best_average = net, average
        if average <= ZERO_DRAWDOWN or previous - average <= MIN_IMPROVEMENT:
            break
        previous = average
    return best_weights


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = WINDOW
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        sessions = len(prices)
        if sessions < WINDOW or sessions % REBALANCE_EVERY != 0:
            return None
        window = prices.iloc[-WINDOW:]
        closes = window.to_numpy(dtype=float)
        complete = (np.isfinite(closes) & (closes > 0.0)).all(axis=0)
        tickers = sorted(window.columns[complete])
        if not tickers:
            return None
        values = window[tickers].to_numpy(dtype=float)
        try:
            net = _min_drawdown_weights(values / values[-1])
        except np.linalg.LinAlgError:
            return None
        if net is None:
            return None
        return {t: float(w) for t, w in zip(tickers, net) if abs(w) >= MIN_WEIGHT}
