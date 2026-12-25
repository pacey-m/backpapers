"""High-yield credit timing with a gradual-transition regime model (HYG vs IEI).

Paper: Kumar, P., Sathyajit, R. and Rudin, A. (2023), "Modeling Credit Spreads
through Regime Switching with Gradual Transition", The Journal of Fixed Income.
doi:10.3905/jfi.2023.1.164

Rules (meta.json "rules"):
1. Decide at the last session of each week using only closes up to and including
   that date. Use at most the latest 700 sessions on which both HYG and IEI have
   a close.
2. Sample weekly observations by taking the decision date and every 5th session
   counting backwards from it, then order them oldest to newest. If fewer than
   104 observations are available, hold no position.
3. Let y_t = ln(HYG close / IEI close) at each observation, t = 0..T. Fit
   y_t = a + g*t by ordinary least squares over the window. The spread proxy is
   z_t = -(y_t - a - g*t), so a higher z means a wider spread. g is the estimated
   weekly carry drift.
4. Model z with a 2-state hidden Markov chain and gradual adjustment:
   z_t = mu_s + phi*(z_{t-1} - mu_s) + sigma_s*e_t, where s is the state at time
   t, e_t is standard normal, mu_s and sigma_s depend on the state, and phi is
   common to both states. The likelihood is conditional on z_0.
5. Estimate by EM (Baum-Welch with scaled forward-backward), starting fresh on
   every decision date. Initial values: mu_0 = mean of z values at or below the
   window median, mu_1 = mean of z values above it, phi = 0.9, both sigma^2 =
   variance of the weekly changes of z, transition matrix with 0.95 on the
   diagonal and 0.05 off it, initial state probabilities 0.5 each.
6. M-step, in this order: update the transition matrix from the expected
   transition counts and the initial probabilities from the first smoothed
   probabilities. Then update each mu_s = sum(gamma_s*(z_t - phi*z_{t-1})) /
   ((1 - phi)*sum(gamma_s)). Then update phi = sum over s and t of
   gamma_s/sigma_s^2 * (z_{t-1} - mu_s)*(z_t - mu_s), divided by sum over s and t
   of gamma_s/sigma_s^2 * (z_{t-1} - mu_s)^2, and clip it to [0, 0.98]. Then
   update each sigma_s^2 as the gamma-weighted mean squared residual, floored at
   5% of the variance of the weekly changes of z.
7. Stop EM after 100 iterations, or earlier when the log-likelihood improves by
   less than 1e-6.
8. Take the filtered state probabilities at the latest observation and multiply
   them by the transition matrix to get next week's state probabilities p_j. The
   expected spread change is E[dz] = sum_j p_j*(1 - phi)*(mu_j - z_T).
9. The forecast next-week log return of HYG relative to IEI is f = g - E[dz].
10. If f > 0, hold +100% HYG and -100% IEI. If f < 0, hold -100% HYG and +100%
    IEI. If f = 0, hold no position. Positions are reset to these weights every
    week.

Implementation notes
* lookback = 700 sessions. Rows missing either close are dropped first.
* The engine's one forced initial decision is not a week-end; it is treated like
  any other decision date, with sampling counted back from it.
* Variances of z changes use the population formula (ddof = 0).
* The M-step uses the previous phi for mu, the new mu and previous sigma for phi,
  and the new mu and phi for sigma. A state whose total gamma is below 1e-8 keeps
  its previous mu and sigma.
* Emission densities are floored at 1e-300.
* If z has no variation or the forecast is not finite, hold no position.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MAX_SESSIONS = 700
STEP = 5
MIN_OBS = 104
PHI_INIT = 0.9
PHI_MAX = 0.98
STAY_INIT = 0.95
VAR_FLOOR_FRACTION = 0.05
MAX_ITER = 100
TOL = 1e-6
MIN_GAMMA = 1e-8
MIN_DENSITY = 1e-300


def _forward(
    z: np.ndarray,
    mu: np.ndarray,
    phi: float,
    var: np.ndarray,
    trans: np.ndarray,
    init: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Emission densities, filtered probabilities and scale factors for z_1..z_T."""
    resid = z[1:, None] - (mu + phi * (z[:-1, None] - mu))
    dens = np.exp(-0.5 * resid ** 2 / var) / np.sqrt(2.0 * math.pi * var)
    dens = np.maximum(dens, MIN_DENSITY)
    alpha = np.empty_like(dens)
    scale = np.empty(len(dens))
    prior = init
    for k in range(len(dens)):
        joint = prior * dens[k]
        scale[k] = joint.sum()
        alpha[k] = joint / scale[k]
        prior = alpha[k] @ trans
    return dens, alpha, scale


def _backward(dens: np.ndarray, scale: np.ndarray, trans: np.ndarray) -> np.ndarray:
    """Scaled backward variables."""
    beta = np.ones_like(dens)
    for k in range(len(dens) - 2, -1, -1):
        beta[k] = trans @ (dens[k + 1] * beta[k + 1]) / scale[k + 1]
    return beta


def _next_week_change(z: np.ndarray) -> float | None:
    """Fit the regime model by EM and return E[dz] for next week."""
    change_var = float(np.var(np.diff(z)))
    if not change_var > 0.0:
        return None

    median = np.median(z)
    mu = np.array([z[z <= median].mean(), z[z > median].mean()])
    phi = PHI_INIT
    var = np.array([change_var, change_var])
    trans = np.array([[STAY_INIT, 1.0 - STAY_INIT], [1.0 - STAY_INIT, STAY_INIT]])
    init = np.array([0.5, 0.5])
    lag = z[:-1, None]
    cur = z[1:, None]

    previous_ll = -math.inf
    for _ in range(MAX_ITER):
        dens, alpha, scale = _forward(z, mu, phi, var, trans, init)
        log_likelihood = float(np.log(scale).sum())
        if log_likelihood - previous_ll < TOL:
            break
        previous_ll = log_likelihood

        beta = _backward(dens, scale, trans)
        gamma = alpha * beta
        gamma = gamma / gamma.sum(axis=1, keepdims=True)
        counts = trans * (alpha[:-1].T @ (dens[1:] * beta[1:] / scale[1:, None]))

        row_totals = counts.sum(axis=1, keepdims=True)
        trans = np.where(row_totals > 0.0, counts / np.where(row_totals > 0.0, row_totals, 1.0), trans)
        init = gamma[0]

        totals = gamma.sum(axis=0)
        active = totals >= MIN_GAMMA
        safe_totals = np.where(active, totals, 1.0)
        new_mu = (gamma * (cur - phi * lag)).sum(axis=0) / ((1.0 - phi) * safe_totals)
        mu = np.where(active, new_mu, mu)

        weight = gamma / var
        denominator = float((weight * (lag - mu) ** 2).sum())
        if denominator > 0.0:
            numerator = float((weight * (lag - mu) * (cur - mu)).sum())
            phi = min(max(numerator / denominator, 0.0), PHI_MAX)

        resid = cur - (mu + phi * (lag - mu))
        new_var = (gamma * resid ** 2).sum(axis=0) / safe_totals
        new_var = np.maximum(new_var, VAR_FLOOR_FRACTION * change_var)
        var = np.where(active, new_var, var)
    else:
        # All iterations used: filter once more with the final parameters.
        _, alpha, _ = _forward(z, mu, phi, var, trans, init)

    next_prob = alpha[-1] @ trans
    return float((next_prob * (1.0 - phi) * (mu - z[-1])).sum())


class Strategy(BaseStrategy):
    universe = ["HYG", "IEI"]
    rebalance = "W"
    lookback = MAX_SESSIONS

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {"HYG": 0.0, "IEI": 0.0}
        window = prices[["HYG", "IEI"]].dropna().iloc[-MAX_SESSIONS:]
        # Every 5th session counted back from the latest one, oldest first.
        sampled = window.iloc[(len(window) - 1) % STEP::STEP]
        if len(sampled) < MIN_OBS:
            return flat

        y = np.log(sampled["HYG"].to_numpy(dtype=float) / sampled["IEI"].to_numpy(dtype=float))
        t = np.arange(len(y), dtype=float)
        t_centred = t - t.mean()
        drift = float((t_centred * (y - y.mean())).sum() / (t_centred ** 2).sum())
        intercept = float(y.mean() - drift * t.mean())
        z = -(y - intercept - drift * t)

        expected_change = _next_week_change(z)
        if expected_change is None:
            return flat

        forecast = drift - expected_change
        if not math.isfinite(forecast) or forecast == 0.0:
            return flat
        side = 1.0 if forecast > 0.0 else -1.0
        return {"HYG": side, "IEI": -side}
