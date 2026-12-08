"""Minimum-variance ETF portfolio with understated equity risk.

Paper: Yang, F. (2026), "Volatility Forecast Errors and Portfolio Exposure",
Zenodo. doi:10.5281/zenodo.24018604

Rules (meta.json "rules"):
1. Universe: SPY, EFA, IEF, VNQ, DBC. The equity group is SPY and EFA; the bond
   group is IEF; VNQ and DBC are left unadjusted.
2. On the last session of each month, take the last 252 sessions of daily simple
   returns of the five ETFs. Compute their sample covariance matrix S, using the
   full window with no shrinkage.
3. Equity adjustment: multiply each equity-group asset's volatility by k = 0.75.
   To do this, build a diagonal scaling vector d with d = 0.75 for SPY and EFA
   and d = 1 for the other ETFs, then set the adjusted covariance to
   S_adj[i,j] = d[i]*d[j]*S[i,j]. This leaves correlations unchanged.
4. Long-only minimum-variance weights from S_adj, found with an active-set
   procedure. (1) Start with all assets active. (2) Compute
   w = inv(S_a) * 1 / (1' inv(S_a) * 1) on the active set, where S_a is the
   matching submatrix of S_adj. (3) If any weight is negative, remove the asset
   with the most negative weight and repeat from step 2. (4) Inactive assets get
   weight 0.
5. Weights sum to 1 (fully invested, no leverage, no shorts). Hold these weights
   until the next month-end rebalance.

Implementation notes
* Returns are pct_change of adjusted closes with the first (NaN) row dropped; the
  last 252 returns are used. With fewer than 252 complete return rows the
  strategy holds cash (returns {}).
* S is the sample covariance (ddof = 1), as pandas DataFrame.cov computes it.
* inv(S_a) * 1 is computed with numpy.linalg.solve; if S_a is singular, 1e-10 is
  added to its diagonal and the solve is retried.
* If only one asset remains active it gets weight 1.
* The engine's forced first decision (not a month-end) applies the same rule to
  the latest 252 returns.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LOOKBACK = 252
K_EQUITY = 0.75
EQUITY_GROUP = ("SPY", "EFA")
RIDGE = 1e-10


def _min_var_direction(cov: np.ndarray) -> np.ndarray:
    ones = np.ones(cov.shape[0])
    try:
        return np.linalg.solve(cov, ones)
    except np.linalg.LinAlgError:
        return np.linalg.solve(cov + RIDGE * np.eye(cov.shape[0]), ones)


def _long_only_min_var(cov: np.ndarray) -> np.ndarray:
    n = cov.shape[0]
    active = list(range(n))
    weights = np.zeros(n)
    while active:
        if len(active) == 1:
            weights[active[0]] = 1.0
            return weights
        sub = cov[np.ix_(active, active)]
        x = _min_var_direction(sub)
        total = float(x.sum())
        if not np.isfinite(total) or total == 0.0:
            return np.zeros(n)
        w = x / total
        if (w < 0.0).any():
            del active[int(np.argmin(w))]
            continue
        weights[active] = w
        return weights
    return weights


class Strategy(BaseStrategy):
    universe = ["SPY", "EFA", "IEF", "VNQ", "DBC"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        returns = prices[self.universe].pct_change().iloc[1:].dropna()
        if len(returns) < LOOKBACK:
            return {}
        window = returns.iloc[-LOOKBACK:]
        cov = window.cov().to_numpy()
        d = np.array([K_EQUITY if t in EQUITY_GROUP else 1.0 for t in self.universe])
        cov_adj = cov * np.outer(d, d)
        w = _long_only_min_var(cov_adj)
        if not np.isfinite(w).all() or w.sum() <= 0.0:
            return {}
        return {t: float(w[i]) for i, t in enumerate(self.universe)}
