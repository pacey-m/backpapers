"""Wasserstein-penalised mean-variance stocks versus equal weight.

Paper: Chen, J. (2026), "Wasserstein Penalisation as an Endogenous Breadth
Constraint in Penalised Mean-Variance Portfolio Selection", arXiv:2611.30046.

Rules (meta.json "rules"):
1. Decide on the last session of each week.
2. Universe: the S&P 500 members on the decision date that have all of their
   last 61 adjusted daily closes. N is the number of such stocks.
3. From those 61 closes compute 60 daily simple returns for each stock.
4. Expected return vector mu: each stock's arithmetic mean of the 60 daily
   returns (not annualised).
5. Covariance matrix Sigma: the Ledoit-Wolf (2004) linear shrinkage of the
   60-day sample covariance S (returns demeaned, divided by T = 60) towards m
   times the identity, where m = trace(S)/N. With x_t the demeaned return vector
   of day t, d2 = ||S - mI||_F^2, b2 = min(d2, (1/T^2) * sum over t of
   ||x_t x_t' - S||_F^2), intensity s = b2/d2, and Sigma = s*m*I + (1 - s)*S.
6. Find the weights phi that maximise
   phi'mu - 10 * phi'Sigma phi - 0.001 * ||phi||_2, subject to phi >= 0 and
   sum(phi) = 1. There is no cap on a single position.
7. Set any phi below 0.00001 to zero and rescale the remaining weights to sum
   to 1.
8. The target weight of each eligible stock is phi_i - 1/N (long the robust
   portfolio, short the equal-weighted portfolio, netted stock by stock).
9. Stocks that are not eligible get zero weight. The position is held until the
   next weekly decision and is always on.

Implementation notes
* A close must be present and positive to count as available.
* Following the extraction notes (not meta.rules), all weights are zero when
  fewer than 50 stocks are eligible.
* The optimiser is FISTA from equal weights, restarted when the objective falls,
  with a sort-based Euclidean projection onto the simplex. It stops when the
  largest weight change is below 1e-9 or after 20000 iterations.
* The N x N covariance matrix is never formed: with X the T x N demeaned
  returns, Sigma*phi = s*m*phi + (1 - s) * X'(X phi) / T, and the norms and the
  largest eigenvalue of S come from the T x T matrix X X' / T.
* If d2 <= 0 the shrinkage intensity is 1.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RETURN_DAYS = 60
RISK_AVERSION = 10.0
NORM_PENALTY = 0.001
MIN_WEIGHT = 0.00001
MIN_STOCKS = 50
TOLERANCE = 1e-9
MAX_ITERATIONS = 20000


def project_simplex(v: np.ndarray) -> np.ndarray:
    """Euclidean projection of v onto {w >= 0, sum(w) = 1}."""
    u = np.sort(v)[::-1]
    excess = np.cumsum(u) - 1.0
    last = np.nonzero(u - excess / np.arange(1, len(v) + 1) > 0.0)[0][-1]
    theta = excess[last] / (last + 1)
    return np.maximum(v - theta, 0.0)


def optimise(returns: np.ndarray) -> np.ndarray:
    """Long-only penalised mean-variance weights from a T x N return matrix."""
    t_days, n_stocks = returns.shape
    mu = returns.mean(axis=0)
    x = returns - mu

    # Ledoit-Wolf shrinkage towards m * identity.
    gram = x @ x.T / t_days
    m = float(np.trace(gram)) / n_stocks
    s_norm2 = float((gram ** 2).sum())
    d2 = s_norm2 - n_stocks * m ** 2
    if d2 > 0.0:
        fourth = float(((x ** 2).sum(axis=1) ** 2).sum())
        spread = (fourth - t_days * s_norm2) / t_days ** 2
        s = max(min(d2, spread), 0.0) / d2
    else:
        s = 1.0

    def sigma_times(phi: np.ndarray) -> np.ndarray:
        return s * m * phi + (1.0 - s) * (x.T @ (x @ phi)) / t_days

    def objective(phi: np.ndarray) -> float:
        return float(
            phi @ mu
            - RISK_AVERSION * (phi @ sigma_times(phi))
            - NORM_PENALTY * np.linalg.norm(phi)
        )

    def gradient(phi: np.ndarray) -> np.ndarray:
        return (
            mu
            - 2.0 * RISK_AVERSION * sigma_times(phi)
            - NORM_PENALTY * phi / np.linalg.norm(phi)
        )

    lambda_max = s * m + (1.0 - s) * float(np.linalg.eigvalsh(gram)[-1])
    step = 1.0 / (2.0 * RISK_AVERSION * lambda_max + NORM_PENALTY * math.sqrt(n_stocks))

    phi = np.full(n_stocks, 1.0 / n_stocks)
    value = objective(phi)
    point = phi
    momentum = 1.0
    for _ in range(MAX_ITERATIONS):
        candidate = project_simplex(point + step * gradient(point))
        candidate_value = objective(candidate)
        if candidate_value < value and momentum > 1.0:
            # Restart: drop the momentum and take a plain step from phi.
            point = phi
            momentum = 1.0
            continue
        change = float(np.max(np.abs(candidate - phi)))
        next_momentum = (1.0 + math.sqrt(1.0 + 4.0 * momentum ** 2)) / 2.0
        point = candidate + (momentum - 1.0) / next_momentum * (candidate - phi)
        phi = candidate
        value = candidate_value
        momentum = next_momentum
        if change < TOLERANCE:
            break
    return phi


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "W"
    lookback = RETURN_DAYS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < RETURN_DAYS + 1:
            return {}
        window = prices.iloc[-(RETURN_DAYS + 1):]
        eligible = window.loc[:, (window > 0.0).all(axis=0)]
        n_stocks = eligible.shape[1]
        if n_stocks < MIN_STOCKS:
            return {}

        closes = eligible.to_numpy(dtype=float)
        returns = closes[1:] / closes[:-1] - 1.0

        phi = optimise(returns)
        phi = np.where(phi < MIN_WEIGHT, 0.0, phi)
        phi = phi / phi.sum()

        target = phi - 1.0 / n_stocks
        return {ticker: float(w) for ticker, w in zip(eligible.columns, target)}
