"""HMM regime-filtered short volatility.

Paper: Akandere, A. K. (2026), "Hidden Markov Volatility Regimes: Baum-Welch
Learning, Forward-Looking Wasserstein Filters, Q-Learning, and When Signatures
Matter", SSRN working paper. doi:10.2139/ssrn.7754138

Rules (meta.json "rules"):
1. On each trading day, take the last 501 daily closes of ^GSPC (500 daily log
   returns). If fewer are available, use all available returns, with a minimum
   of 250. Before that, hold SVXY at weight 0.
2. Fit a two-state hidden Markov model with Gaussian emissions (each state has
   its own mean and variance) to these returns using the Baum-Welch (EM)
   algorithm. Use scaled forward-backward recursions.
3. Initialise the model deterministically. Both state means equal the sample
   mean of the window. State 1 variance is 0.5 times the sample variance and
   state 2 variance is 2 times the sample variance. Both self-transition
   probabilities are 0.98. Initial state probabilities are 0.5 and 0.5.
4. Iterate EM until the log-likelihood improves by less than 1e-6 or 200
   iterations are reached. Floor each state variance at 1e-8.
5. Label the state with the larger fitted variance as the turbulent regime.
6. Compute the filtered probability of the turbulent state on the decision date
   with the forward recursion only (the filter, not the smoother).
7. If the filtered turbulent probability is above 0.5, set the SVXY weight to 0
   (all cash). Otherwise set the SVXY weight to 1.0.
8. The ^GSPC weight is always 0. Cash earns nothing. Trades execute at the next
   session's close.

Implementation notes
* The initial state distribution is kept fixed at 0.5/0.5 (not re-estimated),
  the simpler of the two readings allowed by the extraction notes.
* Each EM iteration runs a scaled forward-backward pass with the current
  parameters (giving the log-likelihood), stops if the improvement over the
  previous pass is below 1e-6, and otherwise re-estimates means, variances and
  transition probabilities. At most 200 re-estimations are made. The filtered
  probability is the normalised forward variable at the last return, computed
  with the final parameters.
* Emission densities are computed in logs and each row is rescaled by its
  maximum before the recursion (added back to the log-likelihood), so extreme
  returns cannot underflow both states to zero.
* If the fit produces NaN/inf, the SVXY position is kept unchanged ("None",
  i.e. the previous day's decision; weight 0 if nothing is held), as the
  extraction notes suggest. No state is stored between calls.
* Returning the same weight every day is fine: the engine trades only changes.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW_RETURNS = 500
MIN_RETURNS = 250
SELF_TRANSITION = 0.98
INIT_VAR_LOW = 0.5
INIT_VAR_HIGH = 2.0
TOL = 1e-6
MAX_ITER = 200
VAR_FLOOR = 1e-8
THRESHOLD = 0.5
TRADED = "SVXY"
SIGNAL = "^GSPC"


def _emissions(x: np.ndarray, mu: np.ndarray, var: np.ndarray) -> tuple[np.ndarray, float]:
    """Row-rescaled Gaussian densities (T, 2) and the log of the removed scale."""
    logb = -0.5 * np.log(2.0 * math.pi * var)[None, :] - (x[:, None] - mu[None, :]) ** 2 / (2.0 * var[None, :])
    m = logb.max(axis=1)
    return np.exp(logb - m[:, None]), float(m.sum())


def _forward(b: np.ndarray, pi: np.ndarray, A: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Scaled forward recursion: normalised alphas (T, 2) and scaling factors (T,)."""
    n = b.shape[0]
    alpha = np.empty((n, 2))
    c = np.empty(n)
    p00, p01, p10, p11 = float(A[0, 0]), float(A[0, 1]), float(A[1, 0]), float(A[1, 1])
    b0, b1 = b[:, 0].tolist(), b[:, 1].tolist()
    a0 = float(pi[0]) * b0[0]
    a1 = float(pi[1]) * b1[0]
    for t in range(n):
        if t > 0:
            a0, a1 = (a0 * p00 + a1 * p10) * b0[t], (a0 * p01 + a1 * p11) * b1[t]
        s = a0 + a1
        if not (s > 0.0) or not math.isfinite(s):
            return alpha * np.nan, c * np.nan
        a0 /= s
        a1 /= s
        alpha[t, 0], alpha[t, 1], c[t] = a0, a1, s
    return alpha, c


def _backward(b: np.ndarray, c: np.ndarray, A: np.ndarray) -> np.ndarray:
    n = b.shape[0]
    beta = np.empty((n, 2))
    p00, p01, p10, p11 = float(A[0, 0]), float(A[0, 1]), float(A[1, 0]), float(A[1, 1])
    b0, b1, cl = b[:, 0].tolist(), b[:, 1].tolist(), c.tolist()
    r0, r1 = 1.0, 1.0
    beta[n - 1, 0], beta[n - 1, 1] = r0, r1
    for t in range(n - 2, -1, -1):
        u0 = b0[t + 1] * r0
        u1 = b1[t + 1] * r1
        r0 = (p00 * u0 + p01 * u1) / cl[t + 1]
        r1 = (p10 * u0 + p11 * u1) / cl[t + 1]
        beta[t, 0], beta[t, 1] = r0, r1
    return beta


def _turbulent_probability(x: np.ndarray) -> float:
    """Fit the 2-state Gaussian HMM by Baum-Welch; return filtered P(turbulent) at the end."""
    pi = np.array([0.5, 0.5])
    A = np.array([[SELF_TRANSITION, 1.0 - SELF_TRANSITION], [1.0 - SELF_TRANSITION, SELF_TRANSITION]])
    m = float(x.mean())
    v = max(float(x.var()), VAR_FLOOR)
    mu = np.array([m, m])
    var = np.maximum(np.array([INIT_VAR_LOW * v, INIT_VAR_HIGH * v]), VAR_FLOOR)

    prev_ll = None
    for it in range(MAX_ITER + 1):
        b, log_scale = _emissions(x, mu, var)
        alpha, c = _forward(b, pi, A)
        if not np.all(np.isfinite(c)):
            return float("nan")
        ll = float(np.log(c).sum()) + log_scale
        if prev_ll is not None and ll - prev_ll < TOL:
            break
        if it == MAX_ITER:
            break
        prev_ll = ll
        beta = _backward(b, c, A)
        gamma = alpha * beta
        gamma = gamma / gamma.sum(axis=1, keepdims=True)
        w = b[1:] * beta[1:] / c[1:, None]
        xi = (alpha[:-1, :, None] * A[None, :, :] * w[:, None, :]).sum(axis=0)
        A = xi / xi.sum(axis=1, keepdims=True)
        g = gamma.sum(axis=0)
        mu = (gamma * x[:, None]).sum(axis=0) / g
        var = np.maximum((gamma * (x[:, None] - mu[None, :]) ** 2).sum(axis=0) / g, VAR_FLOOR)
        if not (np.all(np.isfinite(A)) and np.all(np.isfinite(mu)) and np.all(np.isfinite(var))):
            return float("nan")

    b, _ = _emissions(x, mu, var)
    alpha, _ = _forward(b, pi, A)
    turbulent = int(np.argmax(var))
    return float(alpha[-1, turbulent])


class Strategy(BaseStrategy):
    universe = ["SVXY", "^GSPC"]
    rebalance = "D"
    lookback = WINDOW_RETURNS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None]:
        closes = prices[SIGNAL].dropna().iloc[-(WINDOW_RETURNS + 1):]
        closes = closes[closes > 0]
        x = np.diff(np.log(closes.to_numpy(dtype=float)))
        if len(x) < MIN_RETURNS:
            return {TRADED: 0.0, SIGNAL: 0.0}
        p_turb = _turbulent_probability(x)
        if not math.isfinite(p_turb):
            return {TRADED: None, SIGNAL: 0.0}
        return {TRADED: 0.0 if p_turb > THRESHOLD else 1.0, SIGNAL: 0.0}
