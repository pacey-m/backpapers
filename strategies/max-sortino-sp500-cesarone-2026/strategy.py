"""Maximum Sortino ratio portfolio of S&P 500 stocks.

Paper: Cesarone, F., Corradini, M. and Giunta, N. (2026), "Semivariance and
Semivolatility in Portfolio Selection: A Unified Framework for Downside-Risk
Portfolio Models", arXiv:2611.32638.

Rules (meta.json "rules"):
1. On the last session of each month, take the stocks that are S&P 500 members
   on that date and have a complete adjusted close history for the last 501
   sessions. Compute 500 simple daily returns for each.
2. For each such stock i, compute the mean daily return mu_i and the below-zero
   semideviation s_i = sqrt(mean(min(r_it, 0)^2)) over the 500 returns. The
   stock's ratio is mu_i / s_i. Drop stocks with s_i = 0.
3. Candidate set: the 50 stocks with the highest ratio mu_i / s_i. If fewer than
   50 stocks have mu_i > 0, the set still contains 50 stocks.
4. Portfolio semideviation for weights y: rho(y) = sqrt(mean over the 500 days
   of min(sum_i y_i r_it, 0)^2), the downside below zero of the portfolio's
   daily in-sample returns.
5. Solve the convex program: minimise rho(y)^2 over the candidate stocks,
   subject to y_i >= 0 and sum_i mu_i y_i = 1 (Schaible reformulation of
   maximising (mu'x)/rho(x) over the long-only simplex).
6. Set the portfolio weights to x = y / sum(y). Set weights below 1e-6 to zero
   and renormalise so the weights sum to 1 (fully invested, long-only, no cap
   on individual weights).
7. Hold these target weights until the next month-end rebalance. All other
   S&P 500 members get weight 0.
8. Fallback: if no candidate has mu_i > 0, or the solver fails, hold the 50
   candidates in equal weight.

Implementation notes
* lookback = 501 sessions (501 closes give 500 returns). Only columns with no
  NaN in that window are used. If the window has fewer than 501 rows (not
  enough history at the first decision), no positions are held.
* Ranking ties are broken by ticker (alphabetical), so the result is
  deterministic.
* The program is solved by projected gradient with step 1/L,
  L = 2/T * largest eigenvalue of R'R; up to 5000 iterations, stopping when
  the relative change in the objective falls below 1e-12. The projection onto
  {y >= 0, mu'y = 1} is y = max(v - lambda*mu, 0), with lambda found by
  bisection after expanding a bracket.
* The start point is 1/(mu'1) times the ones vector if mu'1 > 0, otherwise all
  weight on the candidate with the largest mu_i (y = 1/mu_i).
* "Solver fails" means a non-finite result, a violated constraint
  (|mu'y - 1| > 1e-6) or a failed bracket; then the equal-weight fallback is used.
* Candidates with mu_i <= 0 may receive weight (allowed by the rules).
* The engine's forced first decision is not a month-end; the same rules apply
  to its latest 501 closes.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW_CLOSES = 501
N_CANDIDATES = 50
MIN_WEIGHT = 1e-6
MAX_ITER = 5000
REL_TOL = 1e-12
BISECT_ITER = 200
MAX_EXPAND = 200


def _project(v: np.ndarray, mu: np.ndarray) -> np.ndarray | None:
    """Euclidean projection of v onto {y >= 0, mu'y = 1}."""

    def h(lam: float) -> float:
        return float(mu @ np.maximum(v - lam * mu, 0.0))

    lo, hi = -1.0, 1.0
    for _ in range(MAX_EXPAND):
        if h(lo) >= 1.0:
            break
        lo *= 2.0
    else:
        return None
    for _ in range(MAX_EXPAND):
        if h(hi) <= 1.0:
            break
        hi *= 2.0
    else:
        return None
    for _ in range(BISECT_ITER):
        mid = 0.5 * (lo + hi)
        if h(mid) >= 1.0:
            lo = mid
        else:
            hi = mid
    return np.maximum(v - 0.5 * (lo + hi) * mu, 0.0)


def _solve(r: np.ndarray, mu: np.ndarray) -> np.ndarray | None:
    """Minimise mean(min(R y, 0)^2) s.t. y >= 0, mu'y = 1 by projected gradient."""
    t = r.shape[0]
    if mu.sum() > 0.0:
        y = np.ones(len(mu)) / mu.sum()
    else:
        y = np.zeros(len(mu))
        k = int(np.argmax(mu))
        y[k] = 1.0 / mu[k]
    lmax = float(np.linalg.eigvalsh(r.T @ r)[-1])
    big_l = 2.0 / t * lmax
    if not np.isfinite(big_l) or big_l <= 0.0:
        return None
    step = 1.0 / big_l

    def objective(w: np.ndarray) -> float:
        return float(np.mean(np.minimum(r @ w, 0.0) ** 2))

    f_old = objective(y)
    for _ in range(MAX_ITER):
        if f_old == 0.0:
            break
        grad = 2.0 / t * (r.T @ np.minimum(r @ y, 0.0))
        y_new = _project(y - step * grad, mu)
        if y_new is None or not np.all(np.isfinite(y_new)):
            return None
        f_new = objective(y_new)
        y = y_new
        if abs(f_old - f_new) <= REL_TOL * max(abs(f_old), 1e-300):
            break
        f_old = f_new
    if not np.all(np.isfinite(y)) or abs(float(mu @ y) - 1.0) > 1e-6 or y.sum() <= 0.0:
        return None
    return y


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = WINDOW_CLOSES

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < WINDOW_CLOSES:
            return {}
        window = prices.iloc[-WINDOW_CLOSES:]
        window = window.loc[:, window.notna().all() & (window > 0).all()]
        if window.shape[1] == 0:
            return {}

        closes = window.to_numpy(dtype=float)
        rets = closes[1:] / closes[:-1] - 1.0
        mu = rets.mean(axis=0)
        semi = np.sqrt(np.mean(np.minimum(rets, 0.0) ** 2, axis=0))

        stats = pd.DataFrame(
            {"ticker": list(window.columns), "mu": mu, "semi": semi, "col": np.arange(len(mu))}
        )
        stats = stats[(stats["semi"] > 0.0) & np.isfinite(stats["mu"]) & np.isfinite(stats["semi"])]
        if stats.empty:
            return {}
        stats = stats.assign(ratio=stats["mu"] / stats["semi"])
        stats = stats.sort_values(["ratio", "ticker"], ascending=[False, True]).head(N_CANDIDATES)

        tickers = list(stats["ticker"])
        equal = {t: 1.0 / len(tickers) for t in tickers}
        cand_mu = stats["mu"].to_numpy(dtype=float)
        if not (cand_mu > 0.0).any():
            return equal

        cand_r = rets[:, stats["col"].to_numpy()]
        y = _solve(cand_r, cand_mu)
        if y is None:
            return equal

        x = y / y.sum()
        x = np.where(x < MIN_WEIGHT, 0.0, x)
        total = x.sum()
        if total <= 0.0 or not np.isfinite(total):
            return equal
        x = x / total
        return {t: float(w) for t, w in zip(tickers, x) if w > 0.0}
