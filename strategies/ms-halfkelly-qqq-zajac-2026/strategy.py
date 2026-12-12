"""Markov-switching half-Kelly allocation to QQQ.

Paper: Zajac, J. and Dyrek, M. (2026), "Are Calibrated Decision Models
Calibrated on Markets? Geolocated News, Markov Switching and a System One Model
for Nasdaq-100 Allocation", arXiv:2611.26716.

Rules (meta.json "rules"):
1. Decide at the last session of each week (the engine's W schedule). Build a
   weekly price series from QQQ adjusted daily closes, taking the last close of
   each calendar week (ISO week) in the available history. The current decision
   date is the last week in the series.
2. Compute weekly log returns in percent: r_t = 100 * ln(P_t / P_{t-1}). With
   about 700 sessions of history this gives roughly 139 weekly returns. Use all
   of them.
3. Fit a two-regime Gaussian Markov-switching model by maximum likelihood
   (EM / Baum-Welch) on these weekly returns, re-estimating it at every decision
   date. Each regime has its own mean and standard deviation, and there is a
   2x2 transition matrix P. The bear regime is the one with the lower mean.
4. Run the Hamilton filter with the fitted parameters through the last week to
   get the filtered regime probabilities pi_t.
5. Compute the probability of a 4-week decline exactly by summing over all 16
   regime paths (s1..s4). Start from pi_t propagated by P, so each path's
   probability is (pi_t' P)[s1] * P[s1,s2] * P[s2,s3] * P[s3,s4]. Each path
   contributes Phi(-(mu_s1+...+mu_s4) / sqrt(sigma_s1^2+...+sigma_s4^2)).
   The result is p_t.
6. Build the conditional return distributions from the window. For every past
   week s with a known outcome (s <= t-4), compute the 4-week simple return
   R_s = P_{s+4}/P_s - 1 and the label Y_s = 1 if R_s < 0, else 0. Compute the
   mean and variance of R_s separately for Y=1 weeks (m1, v1) and Y=0 weeks
   (m0, v0).
7. Compute the mixture moments: mean = p_t*m1 + (1-p_t)*m0; variance =
   p_t*(v1+m1^2) + (1-p_t)*(v0+m0^2) - mean^2.
8. Compute the risk-free rate over 4 weeks as rf = (^IRX last close / 100) * 4/52.
9. Set the QQQ weight to w = clip(0.5 * (mean - rf) / variance, 0, 1). The
   remainder 1-w stays in cash, which earns nothing in the engine.
10. If fewer than 104 known outcomes exist, or either class has fewer than 5
    observations, or the Markov fit fails, hold 100% QQQ. ^IRX always has
    weight 0.

Implementation notes
* Calendar weeks are pandas "W-SUN" periods (Monday to Sunday), which are the
  ISO weeks. The first week in the window may be partial; it is kept.
* EM is initialised deterministically: bull mean = 75th percentile, bear mean =
  25th percentile of the weekly returns, bull sd = 0.8 * sample sd, bear sd =
  1.5 * sample sd, P = [[0.97, 0.03], [0.05, 0.95]] (state 0 = bull), initial
  probabilities [0.5, 0.5] (re-estimated by EM). Up to 300 iterations, stop
  when the log-likelihood changes by less than 1e-8. Standard deviations are
  floored at 0.1 (percent) and transition probabilities clipped to
  [1e-4, 1 - 1e-4]. The scaled forward-backward recursion avoids underflow.
* "The Markov fit fails" = any non-finite parameter or likelihood, or a zero
  filter normaliser. Reaching 300 iterations without meeting the tolerance is
  not a failure: the last estimates are used.
* Regimes are relabelled so the bear regime has the lower mean; p_t does not
  depend on the labels.
* Class variances use ddof=1. If the mixture variance is <= 0 or NaN, hold
  100% QQQ. ^IRX is forward-filled; if it has no value at all, rf = 0.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HORIZON = 4
MIN_OUTCOMES = 104
MIN_CLASS = 5
KELLY_FRACTION = 0.5
MAX_ITER = 300
TOL = 1e-8
SD_FLOOR = 0.1
P_CLIP = 1e-4


def _phi(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def _densities(r: np.ndarray, mu: np.ndarray, sd: np.ndarray) -> np.ndarray:
    z = (r[:, None] - mu[None, :]) / sd[None, :]
    return np.exp(-0.5 * z * z) / (sd[None, :] * math.sqrt(2.0 * math.pi))


def _forward(r, pi0, P, mu, sd):
    """Scaled forward (Hamilton) filter: normalised alphas, scales, densities."""
    b = _densities(r, mu, sd)
    n = len(r)
    alpha = np.zeros((n, 2))
    c = np.zeros(n)
    prior = pi0
    for t in range(n):
        a = prior * b[t]
        c[t] = a.sum()
        if not np.isfinite(c[t]) or c[t] <= 0.0:
            return None
        alpha[t] = a / c[t]
        prior = alpha[t] @ P
    return alpha, c, b


def _fit_ms(r: np.ndarray):
    """Baum-Welch EM for a 2-state Gaussian HMM. Returns (P, mu, sd, filtered) or None."""
    sample_sd = float(np.std(r, ddof=1))
    mu = np.array([np.percentile(r, 75), np.percentile(r, 25)], dtype=float)
    sd = np.maximum(np.array([0.8 * sample_sd, 1.5 * sample_sd]), SD_FLOOR)
    P = np.array([[0.97, 0.03], [0.05, 0.95]])
    pi0 = np.array([0.5, 0.5])
    n = len(r)
    ll_prev = -np.inf
    for _ in range(MAX_ITER):
        fwd = _forward(r, pi0, P, mu, sd)
        if fwd is None:
            return None
        alpha, c, b = fwd
        ll = float(np.log(c).sum())
        if not np.isfinite(ll):
            return None
        beta = np.ones((n, 2))
        for t in range(n - 2, -1, -1):
            beta[t] = (P @ (b[t + 1] * beta[t + 1])) / c[t + 1]
        gamma = alpha * beta
        gamma = gamma / gamma.sum(axis=1, keepdims=True)
        xi_sum = np.zeros((2, 2))
        for t in range(n - 1):
            xi_sum += alpha[t][:, None] * P * (b[t + 1] * beta[t + 1])[None, :] / c[t + 1]
        pi0 = gamma[0] / gamma[0].sum()
        P_new = xi_sum / gamma[:-1].sum(axis=0)[:, None]
        off = np.clip(np.array([P_new[0, 1], P_new[1, 0]]), P_CLIP, 1.0 - P_CLIP)
        P = np.array([[1.0 - off[0], off[0]], [off[1], 1.0 - off[1]]])
        w = gamma.sum(axis=0)
        mu = (gamma * r[:, None]).sum(axis=0) / w
        var = (gamma * (r[:, None] - mu[None, :]) ** 2).sum(axis=0) / w
        sd = np.maximum(np.sqrt(var), SD_FLOOR)
        if not (np.all(np.isfinite(P)) and np.all(np.isfinite(mu)) and np.all(np.isfinite(sd))):
            return None
        if abs(ll - ll_prev) < TOL:
            break
        ll_prev = ll
    # Relabel so state 1 is the bear regime (lower mean).
    if mu[0] < mu[1]:
        order = np.array([1, 0])
        mu, sd, pi0 = mu[order], sd[order], pi0[order]
        P = P[np.ix_(order, order)]
    fwd = _forward(r, pi0, P, mu, sd)
    if fwd is None:
        return None
    filtered = fwd[0][-1]
    if not np.all(np.isfinite(filtered)):
        return None
    return P, mu, sd, filtered


def _decline_prob(P, mu, sd, filtered) -> float:
    start = filtered @ P
    p = 0.0
    for s1 in range(2):
        for s2 in range(2):
            for s3 in range(2):
                for s4 in range(2):
                    path = (s1, s2, s3, s4)
                    prob = start[s1] * P[s1, s2] * P[s2, s3] * P[s3, s4]
                    m = sum(mu[s] for s in path)
                    v = sum(sd[s] ** 2 for s in path)
                    p += prob * _phi(-m / math.sqrt(v))
    return float(p)


class Strategy(BaseStrategy):
    universe = ["QQQ", "^IRX"]
    rebalance = "W"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        full = {"QQQ": 1.0, "^IRX": 0.0}
        qqq = prices["QQQ"].dropna()
        weekly = qqq.groupby(qqq.index.to_period("W-SUN")).last().to_numpy(dtype=float)
        if len(weekly) < HORIZON + 2 or np.any(weekly <= 0.0):
            return full

        # Known 4-week outcomes and class moments.
        R = weekly[HORIZON:] / weekly[:-HORIZON] - 1.0
        if len(R) < MIN_OUTCOMES:
            return full
        down, up = R[R < 0.0], R[R >= 0.0]
        if len(down) < MIN_CLASS or len(up) < MIN_CLASS:
            return full

        r = 100.0 * np.diff(np.log(weekly))
        fit = _fit_ms(r)
        if fit is None:
            return full
        p = _decline_prob(*fit)
        if not np.isfinite(p):
            return full

        m1, v1 = float(down.mean()), float(down.var(ddof=1))
        m0, v0 = float(up.mean()), float(up.var(ddof=1))
        mean = p * m1 + (1.0 - p) * m0
        variance = p * (v1 + m1 ** 2) + (1.0 - p) * (v0 + m0 ** 2) - mean ** 2
        if not np.isfinite(variance) or variance <= 0.0:
            return full

        irx = prices["^IRX"].ffill()
        last_irx = irx.iloc[-1]
        rf = 0.0 if pd.isna(last_irx) else float(last_irx) / 100.0 * HORIZON / 52.0

        w = KELLY_FRACTION * (mean - rf) / variance
        if not np.isfinite(w):
            return full
        return {"QQQ": float(min(max(w, 0.0), 1.0)), "^IRX": 0.0}
