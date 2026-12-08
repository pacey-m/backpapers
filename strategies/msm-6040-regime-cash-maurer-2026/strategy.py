"""Markov-switching regime filter on a 60/40 SPY/TLT portfolio.

Paper: Maurer, T., Müller-Kett, C. and Zöller, T. (2026), "Mitigating
Sequence-of-Returns Risk with Regime-Switching Asset Allocation: A Comparison of
Econometric and Deep Learning Models in Portfolio Decumulation", Research Square
preprint. doi:10.21203/rs.3.rs-11243482/v1

Rules (meta.json "rules"):
1. Portfolio return series: on each session t in the available history,
   r_t = 0.6 * ln(SPY_t / SPY_{t-1}) + 0.4 * ln(TLT_t / TLT_{t-1}), using
   adjusted closes. Use the most recent 700 sessions available (at least 500 are
   required; with fewer, hold the plain 60/40 mix).
2. Model: a two-state Gaussian Markov-switching model. In state k the return is
   r_t = mu_k + e_t with e_t ~ N(0, sigma_k^2). States follow a first-order
   Markov chain with a 2x2 transition matrix P.
3. Estimation: on every decision date, re-estimate (mu_1, mu_2, sigma_1, sigma_2,
   P, initial state probabilities) by maximum likelihood using the EM
   (Baum-Welch) algorithm on the window, with a deterministic start: both means
   equal to the sample mean, variances equal to 0.5x and 2x the sample variance,
   P diagonal 0.98 and off-diagonal 0.02, initial probabilities 0.5/0.5. Run at
   most 200 iterations and stop when the log-likelihood improves by less than
   1e-8. Floor each variance at 1e-10.
4. Bear state: the state with the larger estimated variance.
5. Signal: run the Hamilton forward filter (filtered probabilities only, never
   smoothed) with the estimated parameters through the decision date. p_t is the
   filtered probability of the bear state on the last session.
6. Allocation: if p_t >= 0.175, target weights are SPY 0 and TLT 0 (100% cash,
   earning nothing). Otherwise target weights are SPY 0.60 and TLT 0.40, reset
   to exactly 60/40 every session.
7. The decision runs daily at the close, and trades execute at the next
   session's close (the engine's one-day delay matches the paper's one-day
   signal lag).

Implementation notes
* lookback = 701 prices give the 700 log returns of the estimation window.
* Forward-backward passes are scaled per step (densities are computed in log
  space and shifted by their per-session maximum before exponentiating), so
  nothing underflows; the log-likelihood adds the shifts back.
* EM loop: each iteration runs the E-step (forward filter + scaled backward pass)
  on the current parameters, which also gives their log-likelihood. If it
  improved by less than 1e-8 on the previous iteration, EM stops with the current
  parameters; otherwise the M-step updates them (smoothed-probability weighted
  means and variances, P_ij = sum xi_t(i,j) / sum gamma_{t-1}(i), initial
  probabilities = gamma_1). The signal is a final forward filter with the
  final parameters.
* If EM fails numerically (NaN/inf or a zero likelihood), the strategy cannot
  remember the previous target (no state is kept), so it infers it from the
  holdings: if positions are held (the previous target was 60/40) it returns
  60/40; if nothing is held it returns None (stay as is, i.e. in cash). On the
  very first decision this keeps cash rather than 60/40 (a rare edge case).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

W_SPY = 0.60
W_TLT = 0.40
WINDOW = 700
MIN_OBS = 500
THRESHOLD = 0.175
MAX_ITER = 200
TOL = 1e-8
VAR_FLOOR = 1e-10
P_STAY = 0.98


def _log_dens(r: np.ndarray, mu: np.ndarray, var: np.ndarray) -> np.ndarray:
    """(T, 2) Gaussian log densities."""
    diff = r[:, None] - mu[None, :]
    return -0.5 * (np.log(2.0 * math.pi * var)[None, :] + diff * diff / var[None, :])


def _forward(dens: np.ndarray, P: np.ndarray, pi: np.ndarray):
    """Hamilton filter on shifted densities. Returns filtered probs and scale factors."""
    d0 = dens[:, 0].tolist()
    d1 = dens[:, 1].tolist()
    p00, p01, p10, p11 = float(P[0, 0]), float(P[0, 1]), float(P[1, 0]), float(P[1, 1])
    n = len(d0)
    f0s = [0.0] * n
    f1s = [0.0] * n
    cs = [0.0] * n
    q0, q1 = float(pi[0]), float(pi[1])
    for t in range(n):
        a0 = q0 * d0[t]
        a1 = q1 * d1[t]
        c = a0 + a1
        if not (c > 0.0) or not math.isfinite(c):
            return None
        f0 = a0 / c
        f1 = a1 / c
        f0s[t], f1s[t], cs[t] = f0, f1, c
        q0 = f0 * p00 + f1 * p10
        q1 = f0 * p01 + f1 * p11
    return np.column_stack([f0s, f1s]), np.array(cs)


def _backward(dens: np.ndarray, P: np.ndarray, cs: np.ndarray) -> np.ndarray:
    d0 = dens[:, 0].tolist()
    d1 = dens[:, 1].tolist()
    c = cs.tolist()
    p00, p01, p10, p11 = float(P[0, 0]), float(P[0, 1]), float(P[1, 0]), float(P[1, 1])
    n = len(d0)
    b0s = [1.0] * n
    b1s = [1.0] * n
    b0, b1 = 1.0, 1.0
    for t in range(n - 2, -1, -1):
        x0 = d0[t + 1] * b0
        x1 = d1[t + 1] * b1
        ct = c[t + 1]
        b0 = (p00 * x0 + p01 * x1) / ct
        b1 = (p10 * x0 + p11 * x1) / ct
        b0s[t], b1s[t] = b0, b1
    return np.column_stack([b0s, b1s])


def _bear_probability(r: np.ndarray) -> float | None:
    """Fit the 2-state model by EM and return the filtered bear probability at the end."""
    m = float(r.mean())
    v = float(r.var())
    mu = np.array([m, m])
    var = np.maximum(np.array([0.5 * v, 2.0 * v]), VAR_FLOOR)
    P = np.array([[P_STAY, 1.0 - P_STAY], [1.0 - P_STAY, P_STAY]])
    pi = np.array([0.5, 0.5])

    prev_ll = -math.inf
    for it in range(MAX_ITER):
        logd = _log_dens(r, mu, var)
        shift = logd.max(axis=1)
        dens = np.exp(logd - shift[:, None])
        fwd = _forward(dens, P, pi)
        if fwd is None:
            return None
        filt, cs = fwd
        ll = float(np.log(cs).sum() + shift.sum())
        if not math.isfinite(ll):
            return None
        if it > 0 and ll - prev_ll < TOL:
            break
        prev_ll = ll

        # E-step: smoothed probabilities and joint transition probabilities.
        beta = _backward(dens, P, cs)
        gamma = filt * beta
        gamma = gamma / gamma.sum(axis=1, keepdims=True)
        right = dens[1:] * beta[1:] / cs[1:, None]          # (T-1, 2) over j
        xi_sum = (filt[:-1].T @ right) * P                   # (2, 2) over i, j

        # M-step.
        wsum = gamma.sum(axis=0)
        if not np.all(np.isfinite(gamma)) or np.any(wsum <= 0.0):
            return None
        mu = (gamma * r[:, None]).sum(axis=0) / wsum
        diff = r[:, None] - mu[None, :]
        var = np.maximum((gamma * diff * diff).sum(axis=0) / wsum, VAR_FLOOR)
        P = xi_sum / gamma[:-1].sum(axis=0)[:, None]
        P = P / P.sum(axis=1, keepdims=True)
        pi = gamma[0].copy()
        if not (np.all(np.isfinite(mu)) and np.all(np.isfinite(var)) and np.all(np.isfinite(P))):
            return None

    logd = _log_dens(r, mu, var)
    dens = np.exp(logd - logd.max(axis=1)[:, None])
    fwd = _forward(dens, P, pi)
    if fwd is None:
        return None
    bear = int(np.argmax(var))
    p = float(fwd[0][-1, bear])
    return p if math.isfinite(p) else None


class Strategy(BaseStrategy):
    universe = ["SPY", "TLT"]
    rebalance = "D"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        logp = np.log(prices[["SPY", "TLT"]].to_numpy(dtype=float))
        rets = W_SPY * np.diff(logp[:, 0]) + W_TLT * np.diff(logp[:, 1])
        rets = rets[np.isfinite(rets)][-WINDOW:]
        invested = {"SPY": W_SPY, "TLT": W_TLT}
        if len(rets) < MIN_OBS:
            return invested

        p_bear = _bear_probability(rets)
        if p_bear is None:
            # EM failed: keep the previous target (inferred from holdings).
            return invested if ctx.holdings else None
        if p_bear >= THRESHOLD:
            return {"SPY": 0.0, "TLT": 0.0}
        return invested
