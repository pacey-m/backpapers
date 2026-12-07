"""Minimum-variance portfolio of AI-energy assets.

Paper: Naifar, N. (2026), "The semiconductor-uranium link in the emerging
AI-energy system: Financial connectedness and portfolio implications",
International Review of Economics & Finance. doi:10.1016/j.iref.2026.106150

Rules (meta.json "rules"):
1. Universe: CPER (copper), URA (uranium), XLU (utilities), SOXX
   (semiconductors), UNG (natural gas).
2. On the last session of each month, take the most recent 251 daily adjusted
   closes of each ETF and compute 250 daily simple returns.
3. Estimate the 5x5 sample covariance matrix of these daily returns
   (pandas .cov(), denominator n-1).
4. Find the long-only, fully invested minimum-variance weights: minimise
   w' S w subject to sum(w) = 1 and w >= 0.
5. Solve this exactly by enumeration. For each of the 31 non-empty subsets of
   the five ETFs, compute the unconstrained minimum-variance weights on that
   subset as w = S_sub^-1 * 1 / (1' S_sub^-1 * 1).
6. Keep only the subsets whose weights are all >= 0. Among these, choose the
   one with the lowest portfolio variance w' S w. ETFs outside the chosen
   subset get weight 0.
7. Hold these weights until the next month-end. The portfolio is always 100%
   invested, with no cash and no shorts.

Implementation notes
* Rows of the window with any NaN are dropped first; the last 251 complete rows
  give the 250 returns. If fewer than 251 complete rows exist, the decision holds
  nothing (all weights 0) until all five ETFs have enough history.
* Each subset is solved with numpy.linalg.solve, falling back to pinv if the
  sub-matrix is singular. Weights >= -1e-12 count as non-negative; they are
  then clipped to 0 and renormalised to sum to 1. Single-asset subsets are
  always feasible, so a solution always exists.
* Subsets are enumerated in a fixed bitmask order; on an exact variance tie the
  first subset found is kept, so the result is deterministic.
* The engine's one forced initial decision (not a month-end) uses the same
  calculation on the latest 251 closes.
* lookback = 300 sessions leaves room to drop incomplete rows and still find 251.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_CLOSES = 251
TOL = 1e-12


def _subset_minvar(cov: np.ndarray, idx: list[int]) -> np.ndarray | None:
    """Unconstrained min-variance weights on a subset, or None if infeasible."""
    sub = cov[np.ix_(idx, idx)]
    ones = np.ones(len(idx))
    try:
        x = np.linalg.solve(sub, ones)
    except np.linalg.LinAlgError:
        x = np.linalg.pinv(sub) @ ones
    total = float(x.sum())
    if not np.isfinite(total) or total == 0.0:
        return None
    w = x / total
    if not np.all(np.isfinite(w)) or np.any(w < -TOL):
        return None
    w = np.clip(w, 0.0, None)
    s = float(w.sum())
    if s <= 0.0:
        return None
    return w / s


class Strategy(BaseStrategy):
    universe = ["CPER", "URA", "XLU", "SOXX", "UNG"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        tickers = list(self.universe)
        window = prices[tickers].dropna()
        if len(window) < N_CLOSES:
            return {t: 0.0 for t in tickers}

        returns = window.iloc[-N_CLOSES:].pct_change().iloc[1:]
        cov = returns.cov().to_numpy(dtype=float)
        n = len(tickers)

        best_var = np.inf
        best = np.zeros(n)
        for mask in range(1, 2 ** n):
            idx = [i for i in range(n) if mask & (1 << i)]
            w_sub = _subset_minvar(cov, idx)
            if w_sub is None:
                continue
            full = np.zeros(n)
            full[idx] = w_sub
            var = float(full @ cov @ full)
            if np.isfinite(var) and var < best_var:
                best_var = var
                best = full

        return {t: float(best[i]) for i, t in enumerate(tickers)}
