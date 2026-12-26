"""Minimum-variance portfolio with a green bond (GARCH-EVT-copula).

Paper: Akhtaruzzaman, M., Banerjee, A. K., Boubaker, S. and Moussa, F. (2023),
"Does green improve portfolio optimisation?", Energy Economics.
doi:10.1016/j.eneco.2023.106831

Rules (meta.json "rules"):
1. Universe: SPY, IEF, GLD, DBC and GRNB. Decide on the last session of each week.
2. Take the most recent 250 daily log returns of each ETF up to and including the
   decision date. Use only dates on which all five have prices. If fewer than 250
   joint returns exist, hold nothing (all weights 0).
3. For each ETF, subtract the window mean from its returns to get residuals e_t,
   and let s2 be the mean of e_t squared. Fit a GARCH(1,1) with variance
   targeting: h_t = (1 - a - b)*s2 + a*e_(t-1)^2 + b*h_(t-1), with h_1 = s2.
4. Choose a from 0.02 to 0.15 and b from 0.75 to 0.98, both in steps of 0.01 and
   keeping a + b <= 0.995, by maximising the Gaussian log-likelihood, the sum of
   -0.5*(ln h_t + e_t^2/h_t).
5. Compute the standardised residuals z_t = e_t / sqrt(h_t) and the next-day
   volatility forecast sigma = sqrt((1 - a - b)*s2 + a*e_T^2 + b*h_T).
6. Model the distribution of each ETF's z with extreme-value tails. The lower
   threshold is the 10% empirical quantile of z and the upper threshold is the
   90% quantile. Exceedances are the positive distances beyond each threshold.
7. Fit a generalised Pareto distribution to each tail by probability-weighted
   moments. Sort the n exceedances y ascending, set a0 = mean(y) and
   a1 = mean((1 - (i - 0.35)/n) * y_i). Then shape xi = 2 - a0/(a0 - 2*a1),
   clipped to [-0.5, 0.5], and scale beta = 2*a0*a1/(a0 - 2*a1).
8. Turn each z_t into a probability u_t. Between the thresholds,
   u = rank/(n_obs + 1). In a tail, let p be the share of observations beyond the
   threshold and y the exceedance. The tail probability is
   q = p*(1 + xi*y/beta)^(-1/xi), or p*exp(-y/beta) if xi is near 0. Set u = q in
   the lower tail and u = 1 - q in the upper tail. Clip u to [0.000001, 0.999999].
9. Gaussian copula: convert each u_t to a standard normal score and compute the
   correlation matrix R of the scores across the five ETFs.
10. For each ETF, evaluate the inverse of its semiparametric distribution
    (generalised Pareto in the tails, linearly interpolated empirical quantiles of
    z in between) at u = (k - 0.5)/10000 for k = 1..10000. Let m be the standard
    deviation of these values.
11. Forecast covariance: Cov_ij = (sigma_i*m_i) * (sigma_j*m_j) * R_ij.
12. Set weights to the global minimum-variance portfolio: minimise w'Cov w
    subject to the weights summing to 1 and each weight being at least 0. There
    is no upper cap, no return forecast and no leverage.
13. Hold these target weights until the next weekly decision. The portfolio is
    always fully invested; it is expected to be dominated by the two bond ETFs.

Implementation notes
* lookback = 260 leaves a little slack over the 251 joint closes that are used.
* The long-only minimum-variance problem is solved exactly: the unconstrained
  solution is computed for all 31 subsets of the five ETFs, and the
  non-negative one with the lowest variance is kept.
* The inverse normal CDF uses Acklam's rational approximation.
* A tail with fewer than 5 exceedances, or with a0 - 2*a1 <= 0, is exponential
  (xi = 0, beta = mean(y)). If 1 + xi*y/beta <= 0, the tail probability is set to
  the clip bound.
* The standard deviation m and the mean of e_t^2 divide by the number of values.
* If an ETF's returns have no variation in the window, nothing is held.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_RETURNS = 250
# GARCH grid in whole percentages; a + b <= 0.995 means i + j <= 99.
GARCH_GRID = [(i / 100, j / 100) for i in range(2, 16) for j in range(75, 99) if i + j <= 99]
LOWER_Q = 0.10
UPPER_Q = 0.90
MIN_EXCEEDANCES = 5
XI_BOUND = 0.5
XI_ZERO = 1e-6
U_CLIP = 1e-6
N_GRID = 10000

# Acklam's inverse normal CDF coefficients.
ACK_A = [-3.969683028665376e01, 2.209460984245205e02, -2.759285104469687e02,
         1.383577518672690e02, -3.066479806614716e01, 2.506628277459239e00]
ACK_B = [-5.447609879822406e01, 1.615858368580409e02, -1.556989798598866e02,
         6.680131188771972e01, -1.328068155288572e01, 1.0]
ACK_C = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e00,
         -2.549732539343734e00, 4.374664141464968e00, 2.938163982698783e00]
ACK_D = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e00,
         3.754408661907416e00, 1.0]
ACK_SPLIT = 0.02425


def _normal_ppf(p: np.ndarray) -> np.ndarray:
    """Standard normal quantile for probabilities strictly between 0 and 1."""
    out = np.empty(p.shape)
    low = p < ACK_SPLIT
    high = p > 1.0 - ACK_SPLIT
    mid = ~(low | high)
    q = p[mid] - 0.5
    r = q * q
    out[mid] = np.polyval(ACK_A, r) * q / np.polyval(ACK_B, r)
    t = np.sqrt(-2.0 * np.log(p[low]))
    out[low] = np.polyval(ACK_C, t) / np.polyval(ACK_D, t)
    t = np.sqrt(-2.0 * np.log(1.0 - p[high]))
    out[high] = -np.polyval(ACK_C, t) / np.polyval(ACK_D, t)
    return out


def _fit_garch(e: np.ndarray) -> tuple[np.ndarray, float]:
    """Return the standardised residuals and next-day volatility forecast."""
    e2 = e ** 2
    s2 = float(e2.mean())
    a = np.array([pair[0] for pair in GARCH_GRID])
    b = np.array([pair[1] for pair in GARCH_GRID])
    omega = (1.0 - a - b) * s2
    h = np.empty((len(e), len(a)))
    h[0] = s2
    for t in range(1, len(e)):
        h[t] = omega + a * e2[t - 1] + b * h[t - 1]
    loglik = -0.5 * (np.log(h) + e2[:, None] / h).sum(axis=0)
    best = int(np.argmax(loglik))
    z = e / np.sqrt(h[:, best])
    sigma = math.sqrt(float(omega[best] + a[best] * e2[-1] + b[best] * h[-1, best]))
    return z, sigma


def _fit_gpd(y: np.ndarray) -> tuple[float, float]:
    """Shape and scale of a generalised Pareto tail by probability-weighted moments."""
    n = len(y)
    if n == 0:
        return 0.0, 0.0
    ordered = np.sort(y)
    a0 = float(ordered.mean())
    i = np.arange(1, n + 1)
    a1 = float(((1.0 - (i - 0.35) / n) * ordered).mean())
    spread = a0 - 2.0 * a1
    if n < MIN_EXCEEDANCES or spread <= 0.0:
        return 0.0, a0
    xi = min(max(2.0 - a0 / spread, -XI_BOUND), XI_BOUND)
    return xi, 2.0 * a0 * a1 / spread


def _tail_prob(y: np.ndarray, p: float, xi: float, beta: float) -> np.ndarray:
    """Probability of lying further out than exceedance y."""
    if len(y) == 0:
        return y
    if abs(xi) < XI_ZERO:
        return p * np.exp(-y / beta)
    base = 1.0 + xi * y / beta
    q = np.full(y.shape, U_CLIP)
    inside = base > 0.0
    q[inside] = p * base[inside] ** (-1.0 / xi)
    return q


def _tail_quantile(ratio: np.ndarray, xi: float, beta: float) -> np.ndarray:
    """Exceedance whose tail probability is ratio * p."""
    if len(ratio) == 0:
        return ratio
    if abs(xi) < XI_ZERO:
        return -beta * np.log(ratio)
    return beta / xi * (ratio ** (-xi) - 1.0)


def _marginal(z: np.ndarray) -> tuple[np.ndarray, float]:
    """Normal scores of z and the dispersion m of its semiparametric distribution."""
    n_obs = len(z)
    lower = float(np.quantile(z, LOWER_Q))
    upper = float(np.quantile(z, UPPER_Q))
    below = z < lower
    above = z > upper
    y_low = lower - z[below]
    y_up = z[above] - upper
    p_low = len(y_low) / n_obs
    p_up = len(y_up) / n_obs
    xi_low, beta_low = _fit_gpd(y_low)
    xi_up, beta_up = _fit_gpd(y_up)

    u = pd.Series(z).rank(method="average").to_numpy() / (n_obs + 1)
    u[below] = _tail_prob(y_low, p_low, xi_low, beta_low)
    u[above] = 1.0 - _tail_prob(y_up, p_up, xi_up, beta_up)
    scores = _normal_ppf(np.clip(u, U_CLIP, 1.0 - U_CLIP))

    grid = (np.arange(1, N_GRID + 1) - 0.5) / N_GRID
    values = np.quantile(z, grid)
    left = grid < p_low
    right = grid > 1.0 - p_up
    if p_low > 0.0:
        values[left] = lower - _tail_quantile(grid[left] / p_low, xi_low, beta_low)
    if p_up > 0.0:
        values[right] = upper + _tail_quantile((1.0 - grid[right]) / p_up, xi_up, beta_up)
    return scores, float(values.std())


def _min_variance(cov: np.ndarray) -> np.ndarray:
    """Exact long-only global minimum-variance weights by subset enumeration."""
    n = len(cov)
    best_w = np.zeros(n)
    best_var = math.inf
    for mask in range(1, 2 ** n):
        idx = [i for i in range(n) if (mask >> i) & 1]
        sub = cov[np.ix_(idx, idx)]
        try:
            x = np.linalg.solve(sub, np.ones(len(idx)))
        except np.linalg.LinAlgError:
            continue
        total = float(x.sum())
        if total <= 0.0:
            continue
        w = x / total
        if w.min() < -1e-12:
            continue
        w = np.clip(w, 0.0, None)
        w = w / w.sum()
        var = float(w @ sub @ w)
        if var < best_var:
            best_var = var
            best_w = np.zeros(n)
            best_w[idx] = w
    return best_w


class Strategy(BaseStrategy):
    universe = ["SPY", "IEF", "GLD", "DBC", "GRNB"]
    rebalance = "W"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        joint = prices[self.universe].dropna()
        if len(joint) < N_RETURNS + 1:
            return flat
        closes = joint.iloc[-(N_RETURNS + 1):].to_numpy(dtype=float)
        returns = np.diff(np.log(closes), axis=0)
        residuals = returns - returns.mean(axis=0)
        if not np.all((residuals ** 2).mean(axis=0) > 0.0):
            return flat

        scores = np.empty(residuals.shape)
        scale = np.empty(len(self.universe))
        for k in range(len(self.universe)):
            z, sigma = _fit_garch(residuals[:, k])
            scores[:, k], m = _marginal(z)
            scale[k] = sigma * m

        corr = np.corrcoef(scores, rowvar=False)
        cov = np.outer(scale, scale) * corr
        if not np.all(np.isfinite(cov)):
            return flat
        w = _min_variance(cov)
        return {t: float(w[k]) for k, t in enumerate(self.universe)}
