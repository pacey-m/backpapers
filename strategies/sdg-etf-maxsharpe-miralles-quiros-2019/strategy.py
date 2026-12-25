"""Rolling maximum-Sharpe portfolio of stocks, bonds and sustainability ETFs.

Paper: Miralles Quirós, J. L., Miralles Quirós, M. M. and Nogueira, J. M. (2019),
"Diversification benefits of using exchange-traded funds in compliance to the
sustainable development goals", Business Strategy and the Environment.
doi:10.1002/bse.2253

Rules (meta.json "rules"):
1. The universe is SPY, AGG, PHO, ICLN, IXJ, DSI and CRBN.
2. At the last session of each month, take the last 252 daily simple returns
   (253 adjusted closes, including that day's) of all seven ETFs. If any ETF has
   fewer, hold no positions.
3. Compute the vector of mean daily returns mu and the sample covariance matrix S
   (divisor n-1) from these returns. The risk-free rate is taken as zero.
4. Choose long-only weights summing to 1 that maximise mu'w / sqrt(w'Sw). Solve
   this exactly by checking every non-empty subset of the seven ETFs: compute
   z = inverse(S_subset) * mu_subset, keep the subset only if every element of z
   is strictly positive, set w = z / sum(z), and pick the kept portfolio with the
   highest ratio.
5. If no ETF has a positive mean return over the window, hold the long-only
   minimum-variance portfolio instead: for every non-empty subset compute
   z = inverse(S_subset) * ones, keep it only if all elements are positive, set
   w = z / sum(z), and pick the one with the lowest variance w'Sw.
6. ETFs outside the chosen subset get weight 0. There is no leverage, no short
   selling and no per-asset cap.
7. Trade to the target weights at every month-end rebalance.

Implementation notes
* Rows with any missing price are dropped before returns are computed; if fewer
  than 253 complete rows remain, all weights are zero.
* The 127 subsets are enumerated as bit masks. A subset whose covariance matrix
  cannot be solved, or whose portfolio variance is not positive, is skipped.
  Exact ties go to the subset with the lowest bit mask.
* Weights below 1e-8 are set to zero (numerical noise).
* The engine's one forced initial decision is not a month-end; the same
  calculation is applied to the 253 closes ending on that date.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RETURN_DAYS = 252
MIN_WEIGHT = 1e-8


def _subset_portfolios(cov: np.ndarray, target: np.ndarray) -> list[np.ndarray]:
    """Full-length weights w = z / sum(z), z = inv(S_sub) * target_sub, for every subset with z > 0."""
    n_assets = len(target)
    portfolios = []
    for mask in range(1, 2 ** n_assets):
        idx = [i for i in range(n_assets) if mask & (1 << i)]
        try:
            z = np.linalg.solve(cov[np.ix_(idx, idx)], target[idx])
        except np.linalg.LinAlgError:
            continue
        if not (np.isfinite(z).all() and (z > 0.0).all()):
            continue
        w = np.zeros(n_assets)
        w[idx] = z / z.sum()
        portfolios.append(w)
    return portfolios


def _max_sharpe(mu: np.ndarray, cov: np.ndarray) -> np.ndarray:
    best = np.zeros(len(mu))
    best_ratio = -math.inf
    for w in _subset_portfolios(cov, mu):
        variance = float(w @ cov @ w)
        if variance <= 0.0:
            continue
        ratio = float(mu @ w) / math.sqrt(variance)
        if ratio > best_ratio:
            best, best_ratio = w, ratio
    return best


def _min_variance(cov: np.ndarray) -> np.ndarray:
    best = np.zeros(len(cov))
    best_variance = math.inf
    for w in _subset_portfolios(cov, np.ones(len(cov))):
        variance = float(w @ cov @ w)
        if 0.0 < variance < best_variance:
            best, best_variance = w, variance
    return best


class Strategy(BaseStrategy):
    universe = ["SPY", "AGG", "PHO", "ICLN", "IXJ", "DSI", "CRBN"]
    rebalance = "M"
    lookback = RETURN_DAYS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices[self.universe].dropna().iloc[-(RETURN_DAYS + 1):]
        if len(window) < RETURN_DAYS + 1:
            return {t: 0.0 for t in self.universe}

        returns = window.pct_change().iloc[1:].to_numpy(dtype=float)
        mu = returns.mean(axis=0)
        cov = np.cov(returns, rowvar=False, ddof=1)

        target = _max_sharpe(mu, cov) if (mu > 0.0).any() else _min_variance(cov)
        return {
            t: (float(w) if w >= MIN_WEIGHT else 0.0)
            for t, w in zip(self.universe, target)
        }
