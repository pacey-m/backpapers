"""Six-asset-class risk parity (equal risk contribution).

Paper: Njoroge, P. (2026), "Price of Ignorance", The Journal of Portfolio
Management. doi:10.3905/jpm.2026.103

Rules (meta.json "rules"):
1. Universe: SPY, EFA, IEF, LQD, DBC, VNQ.
2. On the last session of each month, take the last 252 daily simple returns of
   the six ETFs (the decision date's return included) and compute their sample
   covariance matrix.
3. Find long-only equal-risk-contribution (ERC) weights w, with
   w_i * (Sigma w)_i the same for every asset. Start from inverse-volatility
   weights and run the fixed-point update
   w_i <- (1/6) / (Sigma w)_i * (w' Sigma w), renormalising so the weights sum
   to 1. Repeat until the largest weight change is below 1e-8, or for at most
   500 iterations.
4. The weights sum to 1 (fully invested, no leverage, no shorting). Hold them
   until the next month-end rebalance.

Implementation notes
* lookback = 260 sessions, so the window holds the 253 closes needed for 252
  simple returns. Rows with any NaN return are dropped; with fewer than 252
  complete returns the strategy holds cash (returns {}).
* Covariance is the sample covariance (ddof=1) of the last 252 returns.
* Fallbacks (from the extraction notes): if the covariance matrix is singular,
  a (Sigma w)_i is not positive, or the iteration has not converged after 500
  updates, the weights are inverse-volatility weights normalised to sum to 1.
  Tiny negative weights are clipped to 0 and the weights renormalised. If any
  asset has zero variance, inverse volatility is undefined and the strategy
  holds cash.
* "Converged" means the largest absolute change between successive
  renormalised weight vectors is below 1e-8.
* The engine's forced first decision (two sessions before OOS_START) is not a
  month-end; the same rule is applied on that date's window.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252
TOL = 1e-8
MAX_ITER = 500


class Strategy(BaseStrategy):
    universe = ["SPY", "EFA", "IEF", "LQD", "DBC", "VNQ"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        rets = prices[self.universe].pct_change().iloc[1:].dropna(how="any")
        if len(rets) < WINDOW:
            return {}
        rets = rets.iloc[-WINDOW:]
        sigma = np.cov(rets.to_numpy(dtype=float), rowvar=False, ddof=1)
        n = len(self.universe)

        vols = np.sqrt(np.clip(np.diag(sigma), 0.0, None))
        if not np.all(np.isfinite(vols)) or np.any(vols <= 0.0):
            return {}
        inv_vol = (1.0 / vols) / float(np.sum(1.0 / vols))

        w = self._erc(sigma, inv_vol, n)
        if w is None:
            w = inv_vol

        w = np.clip(w, 0.0, None)
        w = w / float(w.sum())
        return {t: float(w[i]) for i, t in enumerate(self.universe)}

    @staticmethod
    def _erc(sigma: np.ndarray, w0: np.ndarray, n: int) -> np.ndarray | None:
        """Fixed-point ERC iteration; None if singular or not converged."""
        if not np.all(np.isfinite(sigma)) or np.linalg.matrix_rank(sigma) < n:
            return None
        w = w0.copy()
        for _ in range(MAX_ITER):
            marginal = sigma @ w
            port_var = float(w @ marginal)
            if port_var <= 0.0 or np.any(marginal <= 0.0):
                return None
            new_w = (1.0 / n) / marginal * port_var
            new_w = new_w / float(new_w.sum())
            if not np.all(np.isfinite(new_w)):
                return None
            change = float(np.max(np.abs(new_w - w)))
            w = new_w
            if change < TOL:
                return w
        return None
