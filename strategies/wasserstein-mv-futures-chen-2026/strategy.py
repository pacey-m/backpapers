"""Robust mean-variance futures spread (Wasserstein penalty vs equal weight).

Paper: Chen, J. (2026), "Wasserstein Penalisation as an Endogenous Breadth
Constraint in Penalised Mean-Variance Portfolio Selection". arXiv:2611.30046

Rules (meta.json "rules"):
1. Rebalance on the last session of each week. The universe is the 14 front
   futures listed in meta.json.
2. On the decision date, take the last 61 sessions of adjusted closes (up to and
   including that date), forward-filling isolated missing values within the
   window. A market is eligible if all 61 values then exist. Compute 60 simple
   daily returns for each eligible market.
3. Expected return vector mu: the arithmetic mean of each market's 60 daily
   returns (daily units, not annualised).
4. Covariance matrix Sigma: Ledoit-Wolf (2004) shrinkage of the daily covariance
   toward a scaled identity. With T = 60, N eligible markets, demeaned return
   rows x_t and S = X'X/T: m = trace(S)/N; d2 = sum((S - m*I)^2)/N;
   b2 = min(d2, (1/T^2) * sum over t of sum((x_t x_t' - S)^2)/N); s = b2/d2
   (0 if d2 = 0); Sigma = s*m*I + (1 - s)*S.
5. Robust weights phi: maximise phi'mu - 10 * phi'Sigma phi
   - 0.001 * sqrt(sum of phi_i^2), subject to phi_i >= 0 and sum of phi_i = 1.
   The 0.001 is the square root of the Wasserstein radius delta = 1e-6. There is
   no position cap.
6. Target weight of each eligible market: phi_i - 1/N (long the robust
   portfolio, short the equal-weighted one). Ineligible markets get weight 0.
7. Weights are notional exposure as a fraction of NAV. No further scaling or
   volatility targeting is applied; net notional is zero and gross exposure stays
   below 2. If fewer than 2 markets are eligible, all weights are 0.

Implementation notes
* An "isolated" missing value is a single one: the fill is limited to one row, so
  a market with two or more consecutive missing closes in the window (or a
  missing first close) is ineligible.
* A market whose returns are not all finite (a zero price) is also ineligible.
* The optimiser is projected gradient ascent with FISTA momentum, restarted when
  the objective falls, started from equal weights on every date. The step is 1/L
  with L = 20 * lambda_max(Sigma) + 0.001 * sqrt(N).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PRICE_ROWS = 61
RISK_AVERSION = 10.0
PENALTY = 0.001  # sqrt of the Wasserstein radius delta = 1e-6
MIN_MARKETS = 2
MAX_ITER = 20000
TOLERANCE = 1e-10


def _shrunk_covariance(returns: np.ndarray) -> np.ndarray:
    """Ledoit-Wolf shrinkage of the daily covariance toward a scaled identity."""
    t_obs, n = returns.shape
    x = returns - returns.mean(axis=0)
    sample = x.T @ x / t_obs
    identity = np.eye(n)
    m = float(np.trace(sample)) / n
    d2 = float(((sample - m * identity) ** 2).sum()) / n
    outer = x[:, :, None] * x[:, None, :]
    b2 = min(d2, float(((outer - sample) ** 2).sum()) / n / t_obs ** 2)
    shrink = b2 / d2 if d2 > 0.0 else 0.0
    return shrink * m * identity + (1.0 - shrink) * sample


def _project_simplex(v: np.ndarray) -> np.ndarray:
    """Euclidean projection onto {w >= 0, sum(w) = 1} (sort-based)."""
    u = np.sort(v)[::-1]
    excess = np.cumsum(u) - 1.0
    counts = np.arange(1, v.size + 1)
    rho = int(np.nonzero(u - excess / counts > 0.0)[0][-1])
    theta = excess[rho] / (rho + 1)
    return np.maximum(v - theta, 0.0)


def _objective(phi: np.ndarray, mu: np.ndarray, sigma: np.ndarray) -> float:
    return float(
        phi @ mu
        - RISK_AVERSION * (phi @ sigma @ phi)
        - PENALTY * np.linalg.norm(phi)
    )


def _robust_weights(mu: np.ndarray, sigma: np.ndarray) -> np.ndarray:
    n = mu.size
    largest = float(np.linalg.eigvalsh(sigma)[-1])
    step = 1.0 / (2.0 * RISK_AVERSION * largest + PENALTY * math.sqrt(n))
    phi = np.full(n, 1.0 / n)
    value = _objective(phi, mu, sigma)
    point = phi
    momentum = 1.0
    for _ in range(MAX_ITER):
        gradient = (
            mu
            - 2.0 * RISK_AVERSION * (sigma @ point)
            - PENALTY * point / np.linalg.norm(point)
        )
        candidate = _project_simplex(point + step * gradient)
        candidate_value = _objective(candidate, mu, sigma)
        if candidate_value < value and momentum > 1.0:
            # Restart: redo the step from the last accepted point without momentum.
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
    universe = [
        "ES=F", "NQ=F", "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F",
        "HG=F", "ZC=F", "ZS=F", "LE=F", "6E=F", "6J=F", "6A=F",
    ]
    rebalance = "W"
    lookback = PRICE_ROWS

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}
        window = prices.iloc[-PRICE_ROWS:]
        if len(window) < PRICE_ROWS:
            return target

        filled = window.ffill(limit=1)
        complete = [
            t for t in self.universe
            if t in filled.columns and bool(filled[t].notna().all())
        ]
        if len(complete) < MIN_MARKETS:
            return target

        closes = filled[complete].to_numpy(dtype=float)
        returns = closes[1:] / closes[:-1] - 1.0
        finite = np.isfinite(returns).all(axis=0)
        eligible = [t for t, ok in zip(complete, finite) if ok]
        if len(eligible) < MIN_MARKETS:
            return target
        returns = returns[:, finite]

        mu = returns.mean(axis=0)
        sigma = _shrunk_covariance(returns)
        phi = _robust_weights(mu, sigma)

        equal = 1.0 / len(eligible)
        for ticker, weight in zip(eligible, phi):
            target[ticker] = float(weight) - equal
        return target
