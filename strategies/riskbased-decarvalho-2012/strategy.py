"""Beta-hedged minimum variance stock portfolio.

Paper: de Carvalho, R. L., Lu, X. L. and Moulin, P. (2012), "Demystifying Equity
Risk-Based Strategies: A Simple Alpha plus Beta Description", The Journal of
Portfolio Management 38(3). doi:10.3905/jpm.2012.38.3.056

Rules (meta.json "rules"):
1. Rebalance on the last session of each month, using adjusted daily closes up
   to and including that day.
2. Eligible stocks are the S&P 500 members on that date that have all of the
   last 253 closes (252 daily simple returns). SPY is not part of the stock
   selection.
3. Compute the sample covariance matrix of the eligible stocks' 252 daily
   returns. Shrink it halfway towards a constant-correlation target: the target
   keeps each stock's sample variance and sets every pairwise correlation to the
   average of all off-diagonal sample correlations. The estimate is
   0.5 x sample + 0.5 x target.
4. Find the weights that minimise portfolio variance under this estimate,
   subject to every weight being between 0 and 5% and the weights summing to 1
   (long-only, fully invested).
5. Set weights below 0.05% to zero and rescale the remaining stock weights so
   they sum to 1.
6. Estimate the portfolio's beta: apply the final stock weights to the 252 daily
   stock returns to get a portfolio return series, then divide its covariance
   with SPY's daily returns over the same days by the variance of SPY's returns.
   Limit the result to the range 0 to 1.
7. Set the SPY weight to minus that beta. Stock weights sum to +1, so gross
   exposure is between 1 and 2.
8. All stocks not selected, and those no longer eligible, get zero weight. Hold
   the weights until the next month-end.

Implementation notes
* The quadratic programme is solved by accelerated projected gradient (FISTA)
  from equal weights, with step 1/L where L is twice the largest eigenvalue of
  the covariance estimate. The projection onto {0 <= w <= 5%, sum w = 1} finds
  the shift by bisection. It stops when the largest weight change is below 1e-7
  or after 5000 iterations.
* A stock with zero sample variance is dropped before estimation (its
  correlations are undefined).
* Degenerate data: if fewer than 100 stocks are eligible, or SPY lacks any of
  the 253 closes (or has zero variance), all positions are closed.
* Missing prices are never forward-filled.
* The rescaling in rule 5 is applied once; the 5% cap is not re-imposed after it.
* The engine's one forced initial decision is not a month-end; the same
  calculation is applied there.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HEDGE = "SPY"
RETURN_DAYS = 252
SHRINKAGE = 0.5
MAX_STOCK_WEIGHT = 0.05
MIN_KEPT_WEIGHT = 0.0005
MIN_STOCKS = 100
MAX_ITERATIONS = 5000
TOLERANCE = 1e-7
BISECTION_STEPS = 60


def _project(v: np.ndarray) -> np.ndarray:
    """Euclidean projection onto {0 <= w <= cap, sum w = 1}."""
    low = float(v.min()) - MAX_STOCK_WEIGHT  # every weight at the cap
    high = float(v.max())                    # every weight at zero
    for _ in range(BISECTION_STEPS):
        mid = 0.5 * (low + high)
        if np.clip(v - mid, 0.0, MAX_STOCK_WEIGHT).sum() > 1.0:
            low = mid
        else:
            high = mid
    return np.clip(v - 0.5 * (low + high), 0.0, MAX_STOCK_WEIGHT)


def _min_variance(cov: np.ndarray) -> np.ndarray:
    """Long-only, capped, fully invested minimum variance weights (FISTA)."""
    n = cov.shape[0]
    lipschitz = 2.0 * float(np.linalg.eigvalsh(cov)[-1])
    w = np.full(n, 1.0 / n)
    y = w
    momentum = 1.0
    for _ in range(MAX_ITERATIONS):
        w_new = _project(y - 2.0 * (cov @ y) / lipschitz)
        if np.abs(w_new - w).max() < TOLERANCE:
            return w_new
        momentum_new = 0.5 * (1.0 + math.sqrt(1.0 + 4.0 * momentum ** 2))
        y = w_new + (momentum - 1.0) / momentum_new * (w_new - w)
        w, momentum = w_new, momentum_new
    return w


def _shrunk_covariance(returns: np.ndarray) -> np.ndarray:
    """Half sample covariance, half constant-correlation target."""
    centred = returns - returns.mean(axis=0)
    sample = centred.T @ centred / (len(returns) - 1)
    std = np.sqrt(np.diag(sample))
    scale = np.outer(std, std)
    corr = sample / scale
    n = len(std)
    mean_corr = (corr.sum() - np.trace(corr)) / (n * (n - 1))
    target = mean_corr * scale
    np.fill_diagonal(target, np.diag(sample))
    return (1.0 - SHRINKAGE) * sample + SHRINKAGE * target


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = RETURN_DAYS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices.iloc[-(RETURN_DAYS + 1):]
        if len(window) < RETURN_DAYS + 1 or HEDGE not in window.columns:
            return {}
        if window[HEDGE].isna().any():
            return {}

        stocks = window.drop(columns=HEDGE)
        stocks = stocks.loc[:, stocks.notna().all()]
        closes = stocks.to_numpy(dtype=float)
        returns = closes[1:] / closes[:-1] - 1.0

        varying = returns.var(axis=0) > 0.0
        returns = returns[:, varying]
        names = stocks.columns[varying]
        if len(names) < MIN_STOCKS:
            return {}

        weights = _min_variance(_shrunk_covariance(returns))
        weights = np.where(weights < MIN_KEPT_WEIGHT, 0.0, weights)
        weights = weights / weights.sum()

        spy_closes = window[HEDGE].to_numpy(dtype=float)
        spy = spy_closes[1:] / spy_closes[:-1] - 1.0
        spy_centred = spy - spy.mean()
        spy_var = float(spy_centred @ spy_centred)
        if spy_var <= 0.0:
            return {}
        portfolio = returns @ weights
        beta = float((portfolio - portfolio.mean()) @ spy_centred) / spy_var
        beta = min(max(beta, 0.0), 1.0)

        target = {
            str(name): float(weight)
            for name, weight in zip(names, weights)
            if weight > 0.0
        }
        target[HEDGE] = -beta
        return target
