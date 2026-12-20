"""Markov-switching regime probabilities to split SPY and VIX futures (VIXY).

Paper: De la Torre-Torres, O. V., Venegas-Martinez, F. and Martinez-Torre-Enciso,
M. I. (2021), "Enhancing Portfolio Performance and VIX Futures Trading Timing
with Markov-Switching GARCH Models", Mathematics 9(2), 185.
doi:10.3390/math9020185

Rules (meta.json "rules"):
1. Decide on the last session of each week. Take the weekly closes (last
   session of each week) of SPY from the available history (about 700
   sessions, roughly 140 weeks) and compute weekly log returns r_t.
2. Demean the returns by subtracting the sample mean, giving residuals e_t.
3. Fit a two-regime Gaussian Markov-switching model with zero mean and
   regime-specific standard deviations (s=1 low, s=2 high) by EM (Hamilton
   filter plus Baum-Welch smoother) on e_t. Initialise sigma1 = 0.7*std(e),
   sigma2 = 1.8*std(e), transition matrix with 0.95 on the diagonal and 0.05
   off it, and run 100 iterations. Apply a floor of 1e-4 on each sigma. After
   fitting, label the regime with the smaller sigma as 'low' and the other as
   'high'.
4. Take the filtered probability vector at the latest week and multiply it by
   the transition matrix to get the one-step-ahead probabilities p_low and
   p_high (they sum to 1).
5. Target weights: SPY = p_low, VIXY = p_high, no cash and no shorts. Trades
   execute at the next session's close under the engine's standard timing.
6. The portfolio is fully invested at all times. VIXY is expected to carry a
   meaningful weight only in high-volatility episodes.

Implementation notes
* Weekly closes are the last close of each calendar week in the window; the
  decision date's close is the last row. (The engine's forced first decision
  is not a week-end; there the latest close stands in for the week's close.)
* The Hamilton filter uses scaled (normalised) probabilities to avoid
  underflow; the backward pass uses the same scaling constants.
* The rules do not specify the initial regime distribution: it is held fixed
  at (0.5, 0.5) and not re-estimated (simplest reading). std(e) is the
  population standard deviation (ddof=0).
* P[i, j] is the probability of moving from regime i to regime j, so the
  forecast is P^T times the filtered vector (filtered @ P). The filtered
  vector is recomputed with the parameters after the 100th EM iteration.
* Fallbacks (from the extraction notes): fewer than 60 weekly returns, a zero
  sample standard deviation, or any non-finite result -> 100% SPY.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_WEEKS = 60
EM_ITERS = 100
SIGMA_LOW_INIT = 0.7
SIGMA_HIGH_INIT = 1.8
P_STAY = 0.95
SIGMA_FLOOR = 1e-4
FALLBACK = {"SPY": 1.0, "VIXY": 0.0}


def _densities(e: np.ndarray, sigma: np.ndarray) -> np.ndarray:
    """Gaussian zero-mean densities, shape (T, 2)."""
    z = e[:, None] / sigma[None, :]
    return np.exp(-0.5 * z * z) / (sigma[None, :] * math.sqrt(2.0 * math.pi))


def _filter(f: np.ndarray, P: np.ndarray, pi0: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Scaled Hamilton filter: filtered probabilities (T, 2) and scales (T,)."""
    n = f.shape[0]
    alpha = np.zeros((n, 2))
    c = np.zeros(n)
    prior = pi0
    for t in range(n):
        a = prior * f[t]
        c[t] = a.sum()
        alpha[t] = a / c[t]
        prior = alpha[t] @ P
    return alpha, c


def _fit(e: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """EM fit; returns sigma (2,), transition matrix (2, 2), last filtered vector."""
    sd = float(np.std(e))
    sigma = np.array([SIGMA_LOW_INIT * sd, SIGMA_HIGH_INIT * sd])
    sigma = np.maximum(sigma, SIGMA_FLOOR)
    P = np.array([[P_STAY, 1.0 - P_STAY], [1.0 - P_STAY, P_STAY]])
    pi0 = np.array([0.5, 0.5])
    n = len(e)
    for _ in range(EM_ITERS):
        f = _densities(e, sigma)
        alpha, c = _filter(f, P, pi0)
        beta = np.ones((n, 2))
        for t in range(n - 2, -1, -1):
            beta[t] = (P @ (f[t + 1] * beta[t + 1])) / c[t + 1]
        gamma = alpha * beta
        gamma = gamma / gamma.sum(axis=1, keepdims=True)
        xi_sum = np.zeros((2, 2))
        for t in range(n - 1):
            xi_sum += (alpha[t][:, None] * P * (f[t + 1] * beta[t + 1])[None, :]) / c[t + 1]
        P = xi_sum / gamma[:-1].sum(axis=0)[:, None]
        P = P / P.sum(axis=1, keepdims=True)
        var = (gamma * (e[:, None] ** 2)).sum(axis=0) / gamma.sum(axis=0)
        sigma = np.maximum(np.sqrt(var), SIGMA_FLOOR)
    alpha, _ = _filter(_densities(e, sigma), P, pi0)
    return sigma, P, alpha[-1]


class Strategy(BaseStrategy):
    universe = ["SPY", "VIXY"]
    rebalance = "W"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        spy = prices["SPY"].dropna()
        weekly = spy.groupby(spy.index.to_period("W")).last()
        r = np.log(weekly.to_numpy(dtype=float))
        r = np.diff(r)
        r = r[np.isfinite(r)]
        if len(r) < MIN_WEEKS:
            return dict(FALLBACK)
        e = r - r.mean()
        if float(np.std(e)) <= 0.0:
            return dict(FALLBACK)

        with np.errstate(all="ignore"):
            sigma, P, filtered = _fit(e)
            forecast = filtered @ P
        if not (np.all(np.isfinite(sigma)) and np.all(np.isfinite(forecast))):
            return dict(FALLBACK)

        low = int(np.argmin(sigma))
        high = 1 - low
        total = float(forecast.sum())
        if total <= 0.0:
            return dict(FALLBACK)
        p_low = min(max(float(forecast[low]) / total, 0.0), 1.0)
        p_high = 1.0 - p_low
        if high == low:
            return dict(FALLBACK)
        return {"SPY": p_low, "VIXY": p_high}
