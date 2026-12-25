"""Markov-switching turbulence regimes: stocks or Treasuries.

Paper: Kritzman, M. P., Page, S. and Turkington, D. (2012), "Regime Shifts:
Implications for Dynamic Strategies (corrected)", Financial Analysts Journal
68(3). doi:10.2469/faj.v68.n3.3

Rules (meta.json "rules"):
1. Decide on the last session of each week, using only data up to and including
   that day. Use at most the latest 700 sessions of adjusted closes. If fewer
   than 504 daily returns are available, hold no position.
2. Compute daily simple returns of the nine sector ETFs XLB, XLE, XLF, XLI, XLK,
   XLP, XLU, XLV and XLY over the window.
3. Estimate the mean vector mu and the sample covariance matrix S of those
   returns over the whole window. For each day t compute the turbulence
   d_t = (r_t - mu)' S^-1 (r_t - mu) / 9.
4. Average d_t within each calendar week (Monday to Sunday), ending with the week
   of the decision date. Drop the first week of the window, which may be
   partial. Take the natural logarithm of each weekly average to get the series x.
5. Fit a two-state hidden Markov model with Gaussian emissions (each state has
   its own mean and variance) to x by Baum-Welch (EM). Initialise the calm state
   with the mean and variance of the observations at or below the 70th
   percentile of x and the turbulent state with those above it. Start the
   transition matrix at P(calm to calm) = 0.95 and P(turbulent to turbulent) =
   0.90, and the initial state probabilities at 0.7 calm and 0.3 turbulent.
6. Floor each state variance at 0.05. Stop EM after 200 iterations, or earlier
   when the log-likelihood improves by less than 1e-6. The turbulent state is the
   one with the higher fitted mean.
7. Take the filtered probability p of the turbulent state in the latest week. The
   forecast for next week is q = p * P(turbulent to turbulent) + (1 - p) *
   P(calm to turbulent).
8. If q is above 0.5, hold 100% IEF and 0% SPY. Otherwise hold 100% SPY and 0%
   IEF. The sector ETFs always have weight 0.
9. The strategy is expected to be out of equities roughly a quarter to a third
   of the time.

Implementation notes
* Rule 9 describes the expected behaviour; nothing in the code enforces it.
* Sessions with any missing sector return are dropped.
* S uses the sample (n - 1) divisor and is inverted with a pseudo-inverse.
* Weekly average turbulence is floored at 1e-8 before the logarithm.
* The 70th percentile is linearly interpolated. State variances (initial and
  fitted) are probability-weighted population variances, floored at 0.05.
* A state with near-zero total responsibility keeps its previous parameters.
* The model is refitted from the same initialisation on every decision date.
* The engine's one forced initial decision may fall mid-week; the partial week
  up to that day is then the latest weekly observation.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SECTORS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
WINDOW = 700
MIN_RETURNS = 504
TURBULENCE_FLOOR = 1e-8
CALM_PERCENTILE = 70.0
INIT_TRANSITION = ((0.95, 0.05), (0.10, 0.90))  # state 0 = calm, 1 = turbulent
INIT_PROBS = (0.7, 0.3)
VARIANCE_FLOOR = 0.05
MAX_ITERATIONS = 200
TOLERANCE = 1e-6
MIN_RESPONSIBILITY = 1e-10
DENSITY_FLOOR = 1e-300
THRESHOLD = 0.5


def weekly_log_turbulence(returns: pd.DataFrame) -> np.ndarray:
    """Log of the weekly average turbulence, without the first (partial) week."""
    values = returns.to_numpy(dtype=float)
    deviations = values - values.mean(axis=0)
    inverse = np.linalg.pinv(np.cov(values, rowvar=False, ddof=1))
    distance = np.sum((deviations @ inverse) * deviations, axis=1) / values.shape[1]
    daily = pd.Series(distance, index=returns.index)
    weekly = daily.groupby(daily.index.to_period("W-SUN")).mean().iloc[1:]
    return np.log(np.maximum(weekly.to_numpy(dtype=float), TURBULENCE_FLOOR))


def densities(x: np.ndarray, means: np.ndarray, variances: np.ndarray) -> np.ndarray:
    """Gaussian emission density of each observation in each state."""
    squared = (x[:, None] - means) ** 2
    dens = np.exp(-0.5 * squared / variances) / np.sqrt(2.0 * math.pi * variances)
    return np.maximum(dens, DENSITY_FLOOR)


def forward(dens: np.ndarray, trans: np.ndarray,
            init: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Scaled forward recursion: filtered probabilities and scaling factors."""
    alpha = np.empty_like(dens)
    scale = np.empty(len(dens))
    predicted = init
    for t in range(len(dens)):
        joint = predicted * dens[t]
        scale[t] = joint.sum()
        alpha[t] = joint / scale[t]
        predicted = alpha[t] @ trans
    return alpha, scale


def backward(dens: np.ndarray, trans: np.ndarray, scale: np.ndarray) -> np.ndarray:
    """Scaled backward recursion."""
    beta = np.ones_like(dens)
    for t in range(len(dens) - 2, -1, -1):
        beta[t] = trans @ (dens[t + 1] * beta[t + 1]) / scale[t + 1]
    return beta


def fit_hmm(x: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Baum-Welch fit: (means, variances, transition matrix, initial probabilities)."""
    cut = np.percentile(x, CALM_PERCENTILE)
    groups = [x[x <= cut], x[x > cut]]
    # An empty group (all values tied) starts from the whole sample.
    groups = [g if len(g) else x for g in groups]
    means = np.array([g.mean() for g in groups])
    variances = np.maximum(np.array([g.var() for g in groups]), VARIANCE_FLOOR)
    trans = np.array(INIT_TRANSITION)
    init = np.array(INIT_PROBS)

    previous = -math.inf
    for _ in range(MAX_ITERATIONS):
        dens = densities(x, means, variances)
        alpha, scale = forward(dens, trans, init)
        loglik = float(np.log(scale).sum())
        if loglik - previous < TOLERANCE:
            break
        previous = loglik

        beta = backward(dens, trans, scale)
        gamma = alpha * beta
        gamma = gamma / gamma.sum(axis=1, keepdims=True)
        xi = trans * (alpha[:-1].T @ (dens[1:] * beta[1:] / scale[1:, None]))

        init = gamma[0]
        departures = xi.sum(axis=1)
        trans = np.array([
            xi[k] / departures[k] if departures[k] > MIN_RESPONSIBILITY else trans[k]
            for k in range(2)
        ])
        totals = gamma.sum(axis=0)
        for k in range(2):
            if totals[k] > MIN_RESPONSIBILITY:
                means[k] = gamma[:, k] @ x / totals[k]
                spread = gamma[:, k] @ (x - means[k]) ** 2 / totals[k]
                variances[k] = max(spread, VARIANCE_FLOOR)

    return means, variances, trans, init


class Strategy(BaseStrategy):
    universe = ["SPY", "IEF", "XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
    rebalance = "W"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[SECTORS].iloc[-WINDOW:]
        returns = (closes / closes.shift(1) - 1.0).dropna()
        if len(returns) < MIN_RETURNS:
            return {}

        x = weekly_log_turbulence(returns)
        means, variances, trans, init = fit_hmm(x)
        filtered, _ = forward(densities(x, means, variances), trans, init)

        turbulent = int(np.argmax(means))
        calm = 1 - turbulent
        p = float(filtered[-1, turbulent])
        q = p * float(trans[turbulent, turbulent]) + (1.0 - p) * float(trans[calm, turbulent])

        if q > THRESHOLD:
            return {"IEF": 1.0, "SPY": 0.0}
        return {"SPY": 1.0, "IEF": 0.0}
