"""Minimum below-zero semivariance portfolio of S&P 500 stocks.

Paper: Cesarone, F., Corradini, M. and Giunta, N. (2026), "Semivariance and
Semivolatility in Portfolio Selection: A Unified Framework for Downside-Risk
Portfolio Models", arXiv:2611.32638.

Rules (meta.json "rules"):
1. At the last session of each month, take the stocks that are S&P 500 members
   on that date and have a complete adjusted close for each of the last 505
   sessions, which gives 504 daily simple returns. Drop all other stocks for
   this rebalance.
2. Build the return matrix R with 504 rows (days) and n columns (eligible
   stocks), using simple daily returns r = P_t / P_{t-1} - 1.
3. Find long-only weights x (x_i >= 0, sum x_i = 1) that minimise the
   below-zero semivariance f(x) = (1/504) * sum_t (min(R_t·x, 0))^2. There is
   no expected-return constraint and no cap on individual weights.
4. Solve with projected gradient descent on the simplex. Start from equal
   weights 1/n. The gradient is g = -(2/504) * R^T * max(-R x, 0). Each step
   sets x <- ProjectSimplex(x - step * g), with step = 1/Lc and
   Lc = (2/504) * (largest singular value of R)^2. Run 3000 iterations, or stop
   early when the largest absolute weight change in an iteration is below 1e-9.
5. Set weights below 1e-6 to zero and renormalise the rest to sum to 1. These
   are the target weights, held until the next month-end rebalance. Stocks not
   selected get weight 0.
6. The portfolio is always 100% invested long; there is no cash and no short
   position.

Implementation notes
* DEVIATION FORCED BY THE DATA: the SP500 universe's prices start on
  2016-01-04, so the engine allows a lookback of at most 502 sessions. The
  window is therefore 502 closes, giving T = 501 daily returns instead of 504.
  Every "504" in rules 1-4 becomes T = 501 (the objective's 1/T scale, the
  gradient's 2/T and Lc = (2/T) * sigma_max(R)^2 stay mutually consistent, and
  the 1/T factor does not change the minimiser). meta.rules should be updated
  to say 502 sessions / 501 returns.
* If the window holds fewer than 502 rows (possible at the very first
  decisions), the strategy returns no position ({}).
* A stock is eligible only if all closes in the window are present, finite and
  positive. Eligible tickers are sorted by name so the result does not depend
  on column order.
* ProjectSimplex is the standard sort-based Euclidean projection: sort v in
  descending order, find the largest rho with u_rho - (cumsum_rho - 1)/(rho+1)
  > 0, set theta = (cumsum_rho - 1)/(rho + 1) and x = max(v - theta, 0).
* The largest singular value is computed once per rebalance with
  np.linalg.norm(R, 2).
* Fallback (from the extraction notes): with fewer than 2 eligible stocks, a
  zero Lipschitz constant, or a non-finite result, hold equal weights over the
  eligible stocks.
* The forced first decision is not a month-end; it is treated like any other
  rebalance date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW_PRICES = 502        # engine maximum for SP500; 501 daily returns
MAX_ITER = 3000
TOL = 1e-9
MIN_WEIGHT = 1e-6


def _project_simplex(v: np.ndarray) -> np.ndarray:
    """Euclidean projection of v onto {x >= 0, sum x = 1} (sort-based)."""
    u = np.sort(v)[::-1]
    css = np.cumsum(u)
    ind = np.arange(1, v.size + 1)
    cond = u - (css - 1.0) / ind > 0
    rho = int(np.nonzero(cond)[0][-1])
    theta = (css[rho] - 1.0) / (rho + 1.0)
    return np.maximum(v - theta, 0.0)


def _min_semivariance(r: np.ndarray) -> np.ndarray | None:
    """Projected gradient descent for the below-zero semivariance on the simplex."""
    t, n = r.shape
    lc = (2.0 / t) * float(np.linalg.norm(r, 2)) ** 2
    if not np.isfinite(lc) or lc <= 0.0:
        return None
    step = 1.0 / lc
    x = np.full(n, 1.0 / n)
    for _ in range(MAX_ITER):
        g = -(2.0 / t) * (r.T @ np.maximum(-(r @ x), 0.0))
        x_new = _project_simplex(x - step * g)
        change = float(np.max(np.abs(x_new - x)))
        x = x_new
        if change < TOL:
            break
    if not np.all(np.isfinite(x)):
        return None
    x = np.where(x < MIN_WEIGHT, 0.0, x)
    total = float(x.sum())
    if total <= 0.0 or not np.isfinite(total):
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
        vals = window.to_numpy(dtype=float)
        ok = np.all(np.isfinite(vals), axis=0) & np.all(vals > 0.0, axis=0)
        eligible = sorted(str(c) for c, keep in zip(window.columns, ok) if keep)
        n = len(eligible)
        if n == 0:
            return {}

        p = window[eligible].to_numpy(dtype=float)
        r = p[1:] / p[:-1] - 1.0

        x = None
        if n >= 2 and np.all(np.isfinite(r)):
            x = _min_semivariance(r)
        if x is None:
            x = np.full(n, 1.0 / n)

        return {t: float(w) for t, w in zip(eligible, x) if w > 0.0}
