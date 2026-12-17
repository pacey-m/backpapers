"""Isotropic-Mean trend allocation on futures.

Paper: Jeannerod, L., Lapides, M. and Segonne, F. (2026), "On the Geometry of
Signal-Driven Allocations: Between Mean-Variance and Isotropy", arXiv:2612.26674.

Rules (meta.json "rules"):
1. Universe: 10 futures (ES=F, ZN=F, ZB=F, GC=F, CL=F, 6E=F, 6J=F, HG=F, ZC=F,
   NG=F). Use daily returns from the back-adjusted close series.
2. Decide on the last session of each week using the most recent 500 sessions
   of returns (fewer if unavailable, but at least 300). Compute the predictor
   for each asset and session t: p_t = sqrt(1-a^2) * sum_{j>=0} a^j r_{t-j},
   with a = 0.95, truncated at 60 lags. It includes the return of day t.
3. Over the window, estimate with uncentered second moments:
   Omega = mean of r_{t+1} r_{t+1}', Xi = mean of p_t p_t',
   Pi = mean of r_{t+1} p_t' (sample pairs are the predictor at t and the
   return at t+1).
4. Whiten with symmetric inverse square roots from eigendecompositions (floor
   eigenvalues at 1e-12 times the largest): Pit = Omega^{-1/2} Pi Xi^{-1/2}.
   Take the SVD Pit = B S U'. The polar factor is T = B U'.
5. Raw weights: w = Omega^{-1/2} T Xi^{-1/2} p_now, where p_now is the current
   predictor vector.
6. Scale w so the estimated annualised volatility sqrt(252 * w' Omega w)
   equals 10%. If the sum of absolute weights exceeds 2, scale down to 2.
   Positions may be long or short; the rest is cash.

Implementation notes
* Returns are simple daily returns (pct_change) of the back-adjusted closes.
  Rows with any missing return are dropped (the futures series have no gaps,
  so this should never bite).
* "Truncated at 60 lags" is read as 60 terms, j = 0..59 (lag 0 = day t).
  Predictors use the full 60 lags even near the start of the window, taking
  earlier returns from before the window where needed; lookback = 561 prices
  gives 560 returns = 500 window returns + 60 warm-up returns.
* The window is the last 500 returns (or fewer, if the predictor cannot be
  formed that far back). Sample pairs are (p_t, r_{t+1}) with both t and t+1
  inside the window, so 500 window returns give 499 pairs. If the window has
  fewer than 300 returns, the strategy holds nothing.
* Degenerate cases (zero p_now, non-positive largest eigenvalue, zero
  estimated variance, non-finite values) give zero weights.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

UNIVERSE = ["ES=F", "ZN=F", "ZB=F", "GC=F", "CL=F", "6E=F", "6J=F", "HG=F", "ZC=F", "NG=F"]
DECAY = 0.95
N_LAGS = 60
WINDOW = 500
MIN_WINDOW = 300
EIG_FLOOR = 1e-12
TARGET_VOL = 0.10
ANNUAL = 252.0
MAX_GROSS = 2.0


def _inv_sqrt(m: np.ndarray) -> np.ndarray | None:
    """Symmetric inverse square root with eigenvalues floored at 1e-12 x largest."""
    sym = 0.5 * (m + m.T)
    vals, vecs = np.linalg.eigh(sym)
    top = float(vals.max())
    if not math.isfinite(top) or top <= 0.0:
        return None
    vals = np.maximum(vals, EIG_FLOOR * top)
    return (vecs * (1.0 / np.sqrt(vals))) @ vecs.T


class Strategy(BaseStrategy):
    universe = UNIVERSE
    rebalance = "W"
    lookback = 561

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        rets = prices[self.universe].pct_change().iloc[1:].dropna(how="any")
        r = rets.to_numpy(dtype=float)
        n = r.shape[0]
        if n < N_LAGS:
            return flat

        # EMA predictor, truncated at 60 terms; valid from row N_LAGS-1 onward.
        p = np.zeros_like(r)
        for j in range(N_LAGS):
            p[N_LAGS - 1:] += (DECAY ** j) * r[N_LAGS - 1 - j: n - j]
        p *= math.sqrt(1.0 - DECAY ** 2)

        start = max(n - WINDOW, N_LAGS - 1)
        if n - start < MIN_WINDOW:
            return flat
        p_s = p[start: n - 1]        # p_t
        r_s = r[start + 1: n]        # r_{t+1}
        m = p_s.shape[0]

        omega = r_s.T @ r_s / m
        xi = p_s.T @ p_s / m
        pi = r_s.T @ p_s / m

        om_is = _inv_sqrt(omega)
        xi_is = _inv_sqrt(xi)
        if om_is is None or xi_is is None:
            return flat

        pit = om_is @ pi @ xi_is
        b, _, ut = np.linalg.svd(pit)
        polar = b @ ut

        p_now = p[n - 1]
        if not np.all(np.isfinite(p_now)) or not np.any(p_now != 0.0):
            return flat

        w = om_is @ polar @ xi_is @ p_now
        var = float(w @ omega @ w) * ANNUAL
        if not math.isfinite(var) or var <= 0.0:
            return flat
        w = w * (TARGET_VOL / math.sqrt(var))

        gross = float(np.abs(w).sum())
        if gross > MAX_GROSS:
            w = w * (MAX_GROSS / gross)
        if not np.all(np.isfinite(w)):
            return flat

        return {t: float(w[i]) for i, t in enumerate(self.universe)}
