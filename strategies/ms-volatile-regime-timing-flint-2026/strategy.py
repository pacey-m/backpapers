"""Markov-switching volatile-regime timing on South African equities (EZA).

Paper: Flint, E., Chikurunhe, F. and van Schaik, L. (2026), "Understanding
Drawdowns: Evidence, Models and Decision Rules", SSRN. doi:10.2139/ssrn.7685787

Rules (meta.json "rules"):
1. On the last session of each week, take the last 501 adjusted daily closes of
   EZA and compute 500 daily log returns r_t.
2. Fit a two-state Markov-switching AR(1) model to these returns:
   r_t = c_s + phi_s * r_{t-1} + sigma_s * e_t, with e_t standard normal and
   state s in {1,2} following a first-order Markov chain with transition
   probabilities p11 and p22. The intercept, AR coefficient and volatility all
   depend on the state. The first return is used only as the lag, so the model
   is fitted on 499 observations.
3. Estimate the model by maximum likelihood with the EM algorithm. The E-step
   runs the Hamilton filter and the Kim smoother. The M-step uses weighted
   least squares of r_t on [1, r_{t-1}] for each state, weighted by the
   smoothed state probabilities, sets each state variance to the weighted mean
   squared residual, and updates the transition probabilities from the
   smoothed joint probabilities.
4. Initialise every fit deterministically: c_1 = c_2 = sample mean,
   phi_1 = phi_2 = 0, sigma_1 = 0.75 x sample std, sigma_2 = 1.5 x sample std,
   p11 = p22 = 0.95, initial state probabilities equal to 0.5 each.
5. Run at most 200 EM iterations, stopping early when the log-likelihood
   improves by less than 1e-8. Clip each transition probability to
   [0.01, 0.999] and floor each sigma at 1e-6 times the sample std.
6. The volatile regime is the state with the larger estimated sigma. Take its
   filtered probability (from the Hamilton filter, not the smoothed one) on the
   decision date.
7. If that filtered probability is below 0.5, hold 100% of NAV in EZA.
   Otherwise hold 0% EZA, with the capital in cash earning nothing.
8. Trades execute at the next session's close as per the engine; there is no
   other position sizing or leverage.

Implementation notes
* The Hamilton filter runs in probability space, normalising each step; the
  log-likelihood is the sum of the log normalising constants. Divisions are
  guarded with 1e-300.
* Kim smoother: P(s_t|T) = P(s_t|t) * sum_j p_{s_t,j} P(s_{t+1}=j|T) / P(s_{t+1}=j|t);
  joint xi_t(i,j) = P(s_t=i|t) p_ij P(s_{t+1}=j|T) / P(s_{t+1}=j|t).
* "Sample mean" and "sample std" (ddof=1) are taken over the 499 fitted
  observations r_t (the dependent variable). The initial state probabilities
  stay fixed at 0.5 each (the rules do not say to re-estimate them).
* Each EM iteration runs the E-step on the current parameters; if the
  log-likelihood improved by less than 1e-8 over the previous E-step the loop
  stops, otherwise the M-step updates the parameters (at most 200 M-steps).
  The filter is then rerun with the final parameters for the decision date's
  filtered probability.
* M-step: if a state's smoothed weights sum to less than 1e-8, or its 2x2
  normal equations are singular, that state keeps its previous parameters.
* Fewer than 501 closes, any NaN, a non-positive price or a zero sample std
  in the window gives a 0% EZA weight.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EZA"
N_CLOSES = 501
MAX_ITER = 200
TOL = 1e-8
P_MIN, P_MAX = 0.01, 0.999
SIGMA_FLOOR_FRAC = 1e-6
P_INIT = 0.95
EPS = 1e-300
THRESHOLD = 0.5
SQRT_2PI = math.sqrt(2.0 * math.pi)


def _densities(y: np.ndarray, x: np.ndarray, c: np.ndarray, phi: np.ndarray,
               sig: np.ndarray) -> np.ndarray:
    z = (y[:, None] - c[None, :] - phi[None, :] * x[:, None]) / sig[None, :]
    return np.exp(-0.5 * z * z) / (SQRT_2PI * sig[None, :])


def _hamilton(dens: np.ndarray, p11: float, p22: float):
    """Returns filtered P(s_t|t), predicted P(s_t|t-1) and the log-likelihood."""
    n = dens.shape[0]
    filt = np.empty((n, 2))
    pred = np.empty((n, 2))
    a, b = 0.5, 0.5
    ll = 0.0
    for t in range(n):
        pred[t, 0] = a
        pred[t, 1] = b
        j0 = a * dens[t, 0]
        j1 = b * dens[t, 1]
        norm = max(j0 + j1, EPS)
        f0 = j0 / norm
        f1 = j1 / norm
        filt[t, 0] = f0
        filt[t, 1] = f1
        ll += math.log(norm)
        a = f0 * p11 + f1 * (1.0 - p22)
        b = f0 * (1.0 - p11) + f1 * p22
    return filt, pred, ll


def _kim(filt: np.ndarray, pred: np.ndarray, p11: float, p22: float):
    """Smoothed probabilities and summed joint smoothed probabilities n_ij."""
    n = filt.shape[0]
    sm = np.empty((n, 2))
    sm[n - 1] = filt[n - 1]
    n00 = n01 = n10 = n11 = 0.0
    p12, p21 = 1.0 - p11, 1.0 - p22
    for t in range(n - 2, -1, -1):
        r0 = sm[t + 1, 0] / max(pred[t + 1, 0], EPS)
        r1 = sm[t + 1, 1] / max(pred[t + 1, 1], EPS)
        f0, f1 = filt[t, 0], filt[t, 1]
        x00 = f0 * p11 * r0
        x01 = f0 * p12 * r1
        x10 = f1 * p21 * r0
        x11 = f1 * p22 * r1
        sm[t, 0] = x00 + x01
        sm[t, 1] = x10 + x11
        n00 += x00
        n01 += x01
        n10 += x10
        n11 += x11
    return sm, (n00, n01, n10, n11)


def _volatile_prob(r: np.ndarray) -> float | None:
    y = r[1:]
    x = r[:-1]
    mean = float(np.mean(y))
    std = float(np.std(y, ddof=1))
    if not math.isfinite(std) or std <= 0.0:
        return None
    floor = SIGMA_FLOOR_FRAC * std
    c = np.array([mean, mean])
    phi = np.array([0.0, 0.0])
    sig = np.array([0.75 * std, 1.5 * std])
    p11 = p22 = P_INIT
    ones = np.ones_like(y)

    prev_ll = -math.inf
    for _ in range(MAX_ITER):
        filt, pred, ll = _hamilton(_densities(y, x, c, phi, sig), p11, p22)
        if ll - prev_ll < TOL:
            break
        prev_ll = ll
        sm, (n00, n01, n10, n11) = _kim(filt, pred, p11, p22)
        # M-step: state regressions
        c_new, phi_new, sig_new = c.copy(), phi.copy(), sig.copy()
        for s in range(2):
            w = sm[:, s]
            wsum = float(w.sum())
            if wsum < 1e-8:
                continue
            wx = float((w * x).sum())
            a_mat = np.array([[wsum, wx], [wx, float((w * x * x).sum())]])
            b_vec = np.array([float((w * y).sum()), float((w * x * y).sum())])
            try:
                beta = np.linalg.solve(a_mat, b_vec)
            except np.linalg.LinAlgError:
                continue
            if not np.all(np.isfinite(beta)):
                continue
            resid = y - beta[0] * ones - beta[1] * x
            var = float((w * resid * resid).sum()) / wsum
            c_new[s] = float(beta[0])
            phi_new[s] = float(beta[1])
            sig_new[s] = max(math.sqrt(max(var, 0.0)), floor)
        c, phi, sig = c_new, phi_new, sig_new
        # M-step: transition probabilities
        row0 = n00 + n01
        row1 = n10 + n11
        if row0 > EPS:
            p11 = min(max(n00 / row0, P_MIN), P_MAX)
        if row1 > EPS:
            p22 = min(max(n11 / row1, P_MIN), P_MAX)

    filt, _, _ = _hamilton(_densities(y, x, c, phi, sig), p11, p22)
    vol_state = 1 if sig[1] >= sig[0] else 0
    prob = float(filt[-1, vol_state])
    return prob if math.isfinite(prob) else None


class Strategy(BaseStrategy):
    universe = ["EZA"]
    rebalance = "W"
    lookback = 520

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[TICKER].to_numpy(dtype=float)
        if len(closes) < N_CLOSES:
            return {TICKER: 0.0}
        window = closes[-N_CLOSES:]
        if not np.all(np.isfinite(window)) or np.any(window <= 0.0):
            return {TICKER: 0.0}
        r = np.diff(np.log(window))
        prob = _volatile_prob(r)
        if prob is None:
            return {TICKER: 0.0}
        return {TICKER: 1.0 if prob < THRESHOLD else 0.0}
