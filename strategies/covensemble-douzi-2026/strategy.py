"""Covariance-ensemble minimum-variance stocks, market-hedged.

Paper: Douzi, M. (2026), "Do Covariance Ensembles Help Carbon-Capped
Portfolios? Evidence from US Large-Capitalisation Stocks", SSRN.
doi:10.2139/ssrn.7808819

Rules (meta.json "rules"):
1. Rebalance at the last session of each month.
2. Stock universe: the S&P 500 members on the decision date that have all of the
   last 253 daily closes. SPY is never part of the stock basket. Compute 252
   daily simple returns for each stock and for SPY.
3. Estimator 1 (sample): S, the sample covariance matrix of the 252 stock returns
   (demeaned, divided by 252).
4. Estimator 2 (linear shrinkage): Ledoit-Wolf (2004) shrinkage of S toward
   mu*I, where mu is the average sample variance and the shrinkage intensity is
   the standard data-driven estimate clipped to [0, 1].
5. Estimator 3 (one-factor model): regress each stock's returns on SPY returns by
   OLS. The covariance is beta*beta'*var(SPY) plus a diagonal matrix of residual
   variances.
6. Estimator 4 (cluster model): from the sample correlation matrix, form
   distances sqrt(0.5*(1 - correlation)) and run average-linkage agglomerative
   clustering until 10 clusters remain. Replace each within-cluster off-diagonal
   correlation by the average off-diagonal correlation of that cluster, and each
   between-cluster correlation by the average correlation of that pair of
   clusters. Keep the diagonal at 1 and rescale with the sample standard
   deviations.
7. The ensemble covariance is the equal-weighted average (25% each) of the four
   matrices.
8. Find the stock weights that minimise w' * Sigma_ensemble * w subject to the
   weights summing to 1, each between 0 and 5%. Drop weights below 0.01% and
   rescale the rest to sum to 1.
9. Estimate the basket's beta: apply the new weights to the past 252 daily stock
   returns and regress that series on SPY returns. Clip the beta to the range
   0 to 1.
10. Target weights: each stock gets its minimum-variance weight (100% long in
    total) and SPY gets minus the basket beta. Gross exposure is therefore at
    most 200%.

Implementation notes
* All variances and covariances use the divisor 252.
* Stocks with zero return variance are dropped (their correlation is undefined).
* If fewer than 50 stocks qualify, or SPY lacks a full window or has zero
  variance, every weight is zero.
* Ledoit-Wolf intensity is b2/d2, with d2 = ||S - mu*I||_F^2 and
  b2 = min(d2, (1/T^2) * sum_t ||x_t x_t' - S||_F^2).
* Clustering works on tickers sorted alphabetically; distances are updated by
  size-weighted averages and ties go to the lowest index.
* The quadratic programme is solved by FISTA (with a momentum restart) from
  equal weights, projecting onto the capped simplex by bisection.
* The 5% cap applies to the optimisation; the rescaling after dropping tiny
  weights follows rule 8 as written.
* The engine's forced initial decision is not a month-end; the same calculation
  is applied to the window ending on that date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HEDGE = "SPY"
RETURNS = 252
MIN_STOCKS = 50
CLUSTERS = 10
MAX_STOCK_WEIGHT = 0.05
MIN_STOCK_WEIGHT = 0.0001
TOLERANCE = 1e-7
MAX_ITERATIONS = 5000
BISECTIONS = 60


def _shrinkage(x: np.ndarray, sample: np.ndarray) -> np.ndarray:
    """Ledoit-Wolf shrinkage of the sample covariance toward a scaled identity."""
    t, n = x.shape
    mu = float(np.trace(sample)) / n
    target = mu * np.eye(n)
    d2 = float(((sample - target) ** 2).sum())
    if d2 <= 0.0:
        return sample
    row_norms = (x ** 2).sum(axis=1)
    # sum_t ||x_t x_t' - S||^2 = sum_t (x_t'x_t)^2 - T * ||S||^2
    spread = float((row_norms ** 2).sum()) - t * float((sample ** 2).sum())
    b2 = min(d2, spread / t ** 2)
    intensity = min(max(b2 / d2, 0.0), 1.0)
    return intensity * target + (1.0 - intensity) * sample


def _one_factor(x: np.ndarray, market: np.ndarray) -> np.ndarray:
    """Covariance implied by an OLS regression of each stock on SPY."""
    t = x.shape[0]
    market_var = float(market @ market) / t
    beta = (x.T @ market) / t / market_var
    residuals = x - np.outer(market, beta)
    residual_var = (residuals ** 2).sum(axis=0) / t
    return np.outer(beta, beta) * market_var + np.diag(residual_var)


def _cluster_labels(corr: np.ndarray) -> np.ndarray:
    """Average-linkage clustering down to CLUSTERS groups; labels 0..K-1."""
    n = corr.shape[0]
    distance = np.sqrt(np.clip(0.5 * (1.0 - corr), 0.0, None))
    np.fill_diagonal(distance, np.inf)
    size = np.ones(n)
    member = np.arange(n)
    for _ in range(n - CLUSTERS):
        # first minimum in row-major order: lowest indices win ties, and i < j
        i, j = divmod(int(np.argmin(distance)), n)
        merged = (size[i] * distance[i] + size[j] * distance[j]) / (size[i] + size[j])
        merged[i] = np.inf
        merged[j] = np.inf
        distance[i, :] = merged
        distance[:, i] = merged
        distance[j, :] = np.inf
        distance[:, j] = np.inf
        size[i] += size[j]
        member[member == j] = i
    return np.unique(member, return_inverse=True)[1]


def _cluster_model(sample: np.ndarray) -> np.ndarray:
    """Block-averaged correlation matrix rescaled by sample standard deviations."""
    sd = np.sqrt(np.diag(sample))
    scale = np.outer(sd, sd)
    corr = sample / scale
    corr = np.clip(0.5 * (corr + corr.T), -1.0, 1.0)
    np.fill_diagonal(corr, 1.0)

    labels = _cluster_labels(corr)
    onehot = np.eye(int(labels.max()) + 1)[labels]
    counts = onehot.sum(axis=0)
    block_sums = onehot.T @ corr @ onehot
    average = block_sums / np.outer(counts, counts)
    # within a cluster, leave the unit diagonal out of the average
    pairs = counts * (counts - 1.0)
    within = (np.diag(block_sums) - counts) / np.where(pairs > 0.0, pairs, 1.0)
    np.fill_diagonal(average, within)

    model = average[np.ix_(labels, labels)]
    np.fill_diagonal(model, 1.0)
    return model * scale


def _project(v: np.ndarray) -> np.ndarray:
    """Project onto {0 <= w <= cap, sum w = 1} by bisection on the shift."""
    low = float(v.min()) - MAX_STOCK_WEIGHT
    high = float(v.max())
    for _ in range(BISECTIONS):
        mid = 0.5 * (low + high)
        if float(np.clip(v - mid, 0.0, MAX_STOCK_WEIGHT).sum()) > 1.0:
            low = mid
        else:
            high = mid
    return np.clip(v - 0.5 * (low + high), 0.0, MAX_STOCK_WEIGHT)


def _min_variance(cov: np.ndarray) -> np.ndarray:
    """Long-only, capped, fully invested minimum-variance weights (FISTA)."""
    n = cov.shape[0]
    lipschitz = 2.0 * float(np.linalg.eigvalsh(cov)[-1])
    w = np.full(n, 1.0 / n)
    y = w
    momentum = 1.0
    for _ in range(MAX_ITERATIONS):
        w_new = _project(y - 2.0 * (cov @ y) / lipschitz)
        if float(np.max(np.abs(w_new - w))) < TOLERANCE:
            return w_new
        if float((y - w_new) @ (w_new - w)) > 0.0:
            momentum = 1.0
            y = w_new
        else:
            next_momentum = 0.5 * (1.0 + float(np.sqrt(1.0 + 4.0 * momentum ** 2)))
            y = w_new + (momentum - 1.0) / next_momentum * (w_new - w)
            momentum = next_momentum
        w = w_new
    return w


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = RETURNS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices.iloc[-(RETURNS + 1):]
        if len(window) < RETURNS + 1 or HEDGE not in window.columns:
            return {}
        if bool(window[HEDGE].isna().any()):
            return {}

        candidates = sorted(c for c in window.columns if c != HEDGE)
        complete = window[candidates].notna().all()
        names = [c for c in candidates if bool(complete[c])]
        if len(names) < MIN_STOCKS:
            return {}

        closes = window[names].to_numpy(dtype=float)
        returns = closes[1:] / closes[:-1] - 1.0
        varying = returns.var(axis=0) > 0.0
        names = [name for name, keep in zip(names, varying) if keep]
        returns = returns[:, varying]
        if len(names) < MIN_STOCKS:
            return {}

        spy_closes = window[HEDGE].to_numpy(dtype=float)
        spy_returns = spy_closes[1:] / spy_closes[:-1] - 1.0
        market = spy_returns - spy_returns.mean()
        market_ss = float(market @ market)
        if market_ss <= 0.0:
            return {}

        x = returns - returns.mean(axis=0)
        sample = x.T @ x / RETURNS
        ensemble = 0.25 * (
            sample
            + _shrinkage(x, sample)
            + _one_factor(x, market)
            + _cluster_model(sample)
        )

        w = _min_variance(ensemble)
        w = np.where(w >= MIN_STOCK_WEIGHT, w, 0.0)
        w = w / w.sum()

        basket = returns @ w
        beta = float((basket - basket.mean()) @ market) / market_ss
        beta = min(max(beta, 0.0), 1.0)

        target = {name: float(weight) for name, weight in zip(names, w) if weight > 0.0}
        target[HEDGE] = -beta
        return target
