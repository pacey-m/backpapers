"""Daily maximum-Sharpe multi-asset portfolio with Gaussian copula forecasts.

Paper: Gruber, L. and Czado, C. (2015), "Sequential Bayesian Model Selection of
Regular Vine Copulas", Bayesian Analysis 10(4), 937-963. doi:10.1214/14-ba930

Rules (meta.json "rules"):
1. Universe: nine ETFs (IVV, IJH, IJR, HYG, LQD, IYR, REZ, SLV, IAU). The
   portfolio is long-only and fully invested, and it is recomputed at every daily
   close.
2. For each ETF, take daily log returns of the adjusted close,
   y_t = ln(P_t / P_(t-1)). Model each series separately, running forward through
   all the history available on the decision date.
3. Each series follows a local-level variance-discounting dynamic linear model
   with beta = 0.96 and delta = 0.975. Start with a = 0, R = 1e-6, r = 10,
   c = 1e-5. For each return: e = y - a; q = c + R; A = R/q; m = a + A*e;
   n = r + 1; z = (r + e*e/q)/n; C = (R - A*A*q)*z; s = z*c. Then set the next
   priors: a = m, R = C/delta, c = s, r = beta*n.
4. The one-step-ahead forecast of each return is a Student t with r degrees of
   freedom, location a and squared scale q = c + R, all taken from the priors
   before that return is seen. The probability transform of each observed return
   is u_t = T_r((y_t - a_t)/sqrt(q_t)), where T_r is the Student t distribution
   function.
5. Dependence is a Gaussian copula. Map each u_t to a normal score
   x_t = inverse normal CDF of u_t (u_t clipped to [1e-10, 1 - 1e-10]). The copula
   correlation matrix rho is the Pearson correlation of the nine score series over
   the estimation window.
6. The estimation window is the 252 daily returns ending on the last session of
   the most recent completed calendar half-year (June or December) before the
   decision date's half-year. rho is held fixed for the following six months.
7. Joint forecast for the next session: mean mu_i = a_i and covariance
   Sigma_ij = rho_ij * sqrt(q_i * q_j) * r/(r - 2), with rho_ii = 1. Here a, q and
   r are the priors obtained after updating with the decision date's return.
8. Choose the weights w that maximise the predicted annualised Sharpe ratio
   252*w'mu / sqrt(252*w'Sigma*w), with a zero risk-free rate. Recompute them
   every day and trade to them.
9. Constraints: the weights sum to 1 and each lies between 0.05 and 0.25. The
   maximisation is applied even when every feasible portfolio has a negative
   predicted Sharpe ratio.

Implementation notes
* "All the history available" is the price window passed by the engine
  (lookback = 700 sessions). The initial priors wash out long before the
  estimation window, which starts more than 300 returns into the window.
* rho is recomputed on each call from the same fixed window, so it only changes
  when a new half-year starts. No state is kept.
* The Student t tail probability is integrated by Gauss-Legendre quadrature after
  the substitution t = sqrt(r) * tan(theta), using each return's own r. The
  inverse normal CDF is interpolated from a table built with math.erfc.
* The factor sqrt(252) does not change the maximiser, so daily mu and Sigma are
  used. The feasible set has 252 vertices (two weights at 0.25, one at 0.20, six
  at 0.05). If no vertex has a positive mean, the ratio is quasi-convex on the
  whole set, so the best vertex is the exact maximum. Otherwise the ratio is
  quasi-concave where it is positive, and projected gradient ascent from the best
  vertex finds the maximum.
* If the history is too short for the estimation window, or the inputs are not
  finite, nothing is held (the rules do not cover this case).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["IVV", "IJH", "IJR", "HYG", "LQD", "IYR", "REZ", "SLV", "IAU"]

BETA = 0.96
DELTA = 0.975
PRIOR_A = 0.0
PRIOR_R_VAR = 1e-6
PRIOR_DOF = 10.0
PRIOR_C = 1e-5

CORR_WINDOW = 252
U_CLIP = 1e-10

LOWER = 0.05
UPPER = 0.25

MAX_ITER = 2000
STEP_TOL = 1e-10
ARMIJO = 1e-4

GL_NODES, GL_WEIGHTS = np.polynomial.legendre.leggauss(64)

# Lower half of the standard normal CDF: log(p) against z, for p down to about 1e-12.
NORM_Z = np.linspace(-7.0, 0.0, 7001)
NORM_LOG_CDF = np.log([0.5 * math.erfc(-z / math.sqrt(2.0)) for z in NORM_Z])


def _vertices(size: int) -> np.ndarray:
    """All corners of {LOWER <= w <= UPPER, sum w = 1} for nine assets."""
    rows = []
    for i in range(size):
        for j in range(i + 1, size):
            for k in range(size):
                if k in (i, j):
                    continue
                w = np.full(size, LOWER)
                w[i] = UPPER
                w[j] = UPPER
                w[k] = 1.0 - 2.0 * UPPER - (size - 3) * LOWER
                rows.append(w)
    return np.array(rows)


VERTICES = _vertices(len(TICKERS))


def _filter(returns: np.ndarray) -> tuple[np.ndarray, np.ndarray, float, np.ndarray, np.ndarray]:
    """Run the discounting DLM over all returns.

    Returns the standardised one-step forecast errors and their degrees of freedom
    for every return, then the priors (r, a, q) for the next session.
    """
    steps, size = returns.shape
    a = np.full(size, PRIOR_A)
    big_r = np.full(size, PRIOR_R_VAR)
    c = np.full(size, PRIOR_C)
    r = PRIOR_DOF
    errors = np.empty((steps, size))
    dofs = np.empty(steps)
    for t in range(steps):
        e = returns[t] - a
        q = c + big_r
        errors[t] = e / np.sqrt(q)
        dofs[t] = r
        gain = big_r / q
        m = a + gain * e
        n = r + 1.0
        z = (r + e * e / q) / n
        big_c = (big_r - gain * gain * q) * z
        s = z * c
        a = m
        big_r = big_c / DELTA
        c = s
        r = BETA * n
    return errors, dofs, r, a, c + big_r


def _normal_scores(errors: np.ndarray, dofs: np.ndarray) -> np.ndarray:
    """Inverse normal CDF of the Student t CDF of each error."""
    r = dofs[:, None]
    theta0 = np.arctan(np.abs(errors) / np.sqrt(r))
    half = (math.pi / 2.0 - theta0) / 2.0
    theta = theta0[:, :, None] + half[:, :, None] * (GL_NODES + 1.0)
    area = half * (np.cos(theta) ** (r[:, :, None] - 1.0) @ GL_WEIGHTS)
    constant = np.array(
        [math.exp(math.lgamma((v + 1.0) / 2.0) - math.lgamma(v / 2.0)) for v in dofs]
    ) / math.sqrt(math.pi)
    # Probability beyond |error| in one tail; the clip on u is a floor on this.
    tail = np.clip(area * constant[:, None], U_CLIP, 0.5)
    lower_score = np.interp(np.log(tail), NORM_LOG_CDF, NORM_Z)
    return -np.sign(errors) * lower_score


def _project(v: np.ndarray) -> np.ndarray:
    """Euclidean projection onto {LOWER <= w <= UPPER, sum w = 1}."""
    knots = np.sort(np.concatenate([v - UPPER, v - LOWER]))
    totals = np.clip(v[None, :] - knots[:, None], LOWER, UPPER).sum(axis=1)
    shift = np.interp(1.0, totals[::-1], knots[::-1])
    return np.clip(v - shift, LOWER, UPPER)


def _ratio(w: np.ndarray, mu: np.ndarray, sigma: np.ndarray) -> float:
    return float(w @ mu) / math.sqrt(float(w @ sigma @ w))


def _gradient(w: np.ndarray, mu: np.ndarray, sigma: np.ndarray) -> np.ndarray:
    sw = sigma @ w
    var = float(w @ sw)
    return mu / math.sqrt(var) - float(w @ mu) * sw / var ** 1.5


def _max_sharpe(mu: np.ndarray, sigma: np.ndarray) -> np.ndarray:
    means = VERTICES @ mu
    variances = np.einsum("ij,jk,ik->i", VERTICES, sigma, VERTICES)
    ratios = means / np.sqrt(variances)
    best = int(np.argmax(ratios))
    w = VERTICES[best].copy()
    if ratios[best] <= 0.0:
        return w

    value = _ratio(w, mu, sigma)
    grad = _gradient(w, mu, sigma)
    step = 1.0
    for _ in range(MAX_ITER):
        new = _project(w + step * grad)
        move = new - w
        if float(np.abs(move).max()) < STEP_TOL:
            break
        new_value = _ratio(new, mu, sigma)
        if new_value >= value + ARMIJO * float(grad @ move):
            new_grad = _gradient(new, mu, sigma)
            curvature = -float(move @ (new_grad - grad))
            step = float(move @ move) / curvature if curvature > 0.0 else step * 2.0
            step = min(max(step, 1e-6), 1e4)
            w, value, grad = new, new_value, new_grad
        else:
            step *= 0.5
    return w


class Strategy(BaseStrategy):
    universe = ["IVV", "IJH", "IJR", "HYG", "LQD", "IYR", "REZ", "SLV", "IAU"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[TICKERS].to_numpy(dtype=float)
        returns = np.diff(np.log(closes), axis=0)
        if returns.shape[0] < CORR_WINDOW or not np.isfinite(returns).all():
            return {}

        dates = prices.index[1:]
        half_years = np.asarray(dates.year) * 2 + (np.asarray(dates.month) > 6)
        current_half = ctx.date.year * 2 + int(ctx.date.month > 6)
        earlier = np.flatnonzero(half_years < current_half)
        if earlier.size == 0:
            return {}
        end = int(earlier[-1]) + 1
        start = end - CORR_WINDOW
        if start < 0:
            return {}

        errors, dofs, r, a, q = _filter(returns)
        scores = _normal_scores(errors[start:end], dofs[start:end])
        rho = np.corrcoef(scores, rowvar=False)
        np.fill_diagonal(rho, 1.0)

        scale = np.sqrt(q)
        sigma = rho * np.outer(scale, scale) * r / (r - 2.0)
        if not (np.isfinite(sigma).all() and np.isfinite(a).all()):
            return {}

        w = _max_sharpe(a, sigma)
        return {ticker: float(w[i]) for i, ticker in enumerate(TICKERS)}
