"""Mean-variance timing of commodity and currency futures.

Paper: Biasin, M., Cerqueti, R., Giacomini, E., Marinelli, N., Quaranta, A. G.
and Riccetti, L. (2019), "Macro Asset Allocation with Social Impact
Investments", Sustainability 11(11), 3140. doi:10.3390/su11113140
(Applying the paper's method to these futures is our own extension.)

Rules (meta.json "rules"):
1. Universe: the eight futures CL=F, GC=F, HG=F, ZC=F, ZS=F, 6E=F, 6J=F and
   6A=F. Decide at the last session of each month.
2. Data window: take the daily closes available on the decision date (at most
   the last 700 sessions), forward-fill missing values, compute simple daily
   returns, and keep only the dates on which all eight have a return. If fewer
   than 500 such returns exist, hold no positions.
3. Expected return: for each future, mu = 22 times the arithmetic mean of its
   daily returns over the window.
4. Volatility: for each future, fit a GARCH(1,1) to the demeaned daily returns
   e_t with variance targeting. Let s2 be the sample variance of e_t,
   omega = (1 - alpha - beta) * s2, h_1 = s2 and
   h_(t+1) = omega + alpha * e_t^2 + beta * h_t.
5. Choose alpha from {0.01, 0.02, 0.03, 0.05, 0.07, 0.10, 0.15} and beta from
   {0.70, 0.80, 0.85, 0.88, 0.90, 0.92, 0.94, 0.96, 0.98}, keeping only pairs
   with alpha + beta <= 0.995. Take the pair with the highest Gaussian
   log-likelihood, -0.5 * sum(ln h_t + e_t^2 / h_t).
6. 22-session variance forecast: with h_next the one-step-ahead variance after
   the last return, v = sum over k = 1..22 of
   [s2 + (alpha + beta)^(k-1) * (h_next - s2)].
7. Covariance: Sigma_ij = sqrt(v_i) * sqrt(v_j) * rho_ij, where rho is the
   sample correlation matrix of the daily returns over the same window.
8. Weights: w = (1/5) * inverse(Sigma) * mu (risk aversion 5). Weights can be
   positive or negative and are notional exposures as a fraction of NAV.
9. Gross cap: if the sum of absolute weights exceeds 2, multiply all weights by
   2 divided by that sum. Otherwise leave them unscaled.
10. Hold the positions until the next month-end decision.

Implementation notes
* A return computed from a non-positive price (current or previous) is treated
  as missing. Closes are forward-filled only, never backfilled.
* "Sample variance" uses the n - 1 denominator. e_t is demeaned with the window
  mean. h_next is the recursion applied once after the last e_t.
* Likelihood ties go to the first pair in grid order (alpha outer, beta inner).
* If a variance is zero, Sigma is singular or a result is not finite, all
  weights are zero.
* The engine's forced initial decision follows the same rules.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MAX_WINDOW = 700
MIN_RETURNS = 500
HORIZON = 22
RISK_AVERSION = 5.0
GROSS_CAP = 2.0
ALPHAS = (0.01, 0.02, 0.03, 0.05, 0.07, 0.10, 0.15)
BETAS = (0.70, 0.80, 0.85, 0.88, 0.90, 0.92, 0.94, 0.96, 0.98)
MAX_PERSISTENCE = 0.995
GRID = tuple((a, b) for a in ALPHAS for b in BETAS if a + b <= MAX_PERSISTENCE)


def garch_forecast(e: np.ndarray, s2: np.ndarray) -> np.ndarray:
    """22-session variance forecast per column of ``e`` (demeaned returns)."""
    alpha = np.array([a for a, _ in GRID])[:, None]
    beta = np.array([b for _, b in GRID])[:, None]
    omega = (1.0 - alpha - beta) * s2
    h = np.tile(s2, (len(GRID), 1))
    loglik = np.zeros_like(h)
    for e2 in e ** 2:
        loglik += -0.5 * (np.log(h) + e2 / h)
        h = omega + alpha * e2 + beta * h
    best = np.argmax(loglik, axis=0)
    h_next = h[best, np.arange(e.shape[1])]
    persistence = (alpha + beta)[best, 0]
    decay = (persistence[None, :] ** np.arange(HORIZON)[:, None]).sum(axis=0)
    return HORIZON * s2 + decay * (h_next - s2)


class Strategy(BaseStrategy):
    universe = ["CL=F", "GC=F", "HG=F", "ZC=F", "ZS=F", "6E=F", "6J=F", "6A=F"]
    rebalance = "M"
    lookback = MAX_WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}

        closes = prices[self.universe].iloc[-MAX_WINDOW:].ffill()
        previous = closes.shift(1)
        returns = (closes / previous - 1.0).where((closes > 0.0) & (previous > 0.0))
        returns = returns.dropna(how="any")
        if len(returns) < MIN_RETURNS:
            return flat

        r = returns.to_numpy(dtype=float)
        mean = r.mean(axis=0)
        mu = HORIZON * mean
        e = r - mean
        s2 = e.var(axis=0, ddof=1)
        if not np.all(np.isfinite(s2) & (s2 > 0.0)):
            return flat

        v = garch_forecast(e, s2)
        vol = np.sqrt(v)
        sigma = np.outer(vol, vol) * np.corrcoef(r, rowvar=False)
        if not np.all(np.isfinite(sigma)):
            return flat
        try:
            w = np.linalg.solve(sigma, mu) / RISK_AVERSION
        except np.linalg.LinAlgError:
            return flat
        if not np.all(np.isfinite(w)):
            return flat

        gross = float(np.abs(w).sum())
        if gross > GROSS_CAP:
            w = w * (GROSS_CAP / gross)
        return {t: float(x) for t, x in zip(self.universe, w)}
