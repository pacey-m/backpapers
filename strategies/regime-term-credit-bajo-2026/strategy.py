"""Hidden-Markov regime rotation of duration and credit.

Paper: Bajo Traver, M. (2026), "Harvesting Term and Credit Risk Premia: A
Regime-Based Fixed-Income Allocation Framework", The Journal of Fixed Income.
doi:10.3905/jfi.2026.029

Rules (meta.json "rules"):
1. Decide on the last session of each month using only data up to that date.
   Forward-fill missing yield values.
2. Rate observation, for every day in the history window: take the yields ^IRX
   (3 months), ^FVX (60 months), ^TNX (120 months) and ^TYX (360 months), in
   percent. Fit by ordinary least squares the Nelson-Siegel curve
   y(tau) = b0 + b1*(1-exp(-L*tau))/(L*tau)
   + b2*((1-exp(-L*tau))/(L*tau) - exp(-L*tau)), with tau in months and
   L = 0.0609. The observation is x = b0 - y(^IRX).
3. Credit observation: let r = ln(LQD) - ln(IEF). The spread proxy is
   s = (mean of r over the last 252 sessions, including the current one) - r.
   A higher s means corporate spreads are wider than over the past year. It is
   defined only where 252 sessions are available.
4. At each decision, fit two independent hidden Markov models from scratch, one
   to all available daily x and one to all available daily s in the window
   (walk-forward recalibration). Each has 2 states and univariate Student-t
   emissions with fixed 5 degrees of freedom. Location, scale and transition
   probabilities are estimated by EM (Baum-Welch).
5. EM start values: state 0 takes the mean and variance of the observations at
   or below the median, state 1 those above it. The probability of staying in a
   state is 0.98 and the initial state probabilities are 0.5 each. Run at most
   100 iterations and stop when the log-likelihood improves by less than 1e-6.
   Put a floor of 1e-6 on each squared scale.
6. The current regime of each model is the state with the larger filtered
   probability on the decision date. States are labelled by their fitted
   locations.
7. Duration decision: if the current rate state is the one with the higher
   location of x (large term premium), use long duration: TLT for government
   and LQD for corporate. Otherwise use short duration: SHY for government and
   IGSB for corporate.
8. Credit decision: if the current credit state is the one with the lower
   location of s (calm), put 75% in the corporate ETF and 25% in the government
   ETF. If it is the one with the higher location (stress), put 25% in the
   corporate ETF and 75% in the government ETF.
9. The portfolio is always fully invested, long-only and unlevered. The other
   two bond ETFs, IEF and the yield indices get zero weight.
10. If either model has fewer than 250 observations, hold 25% each in TLT, SHY,
    LQD and IGSB.

Implementation notes
* lookback = 700 sessions, which gives about 449 credit observations.
* The initial variances are population variances (divided by n). The initial
  probability of leaving a state is 0.02.
* The initial state probabilities are re-estimated by EM from the smoothed
  probabilities of the first observation.
* The filtered probability is the normalised forward variable at the last
  observation under the final parameters. A tie goes to state 0.
* The yields are in percent and are used as levels. Leading rows without all
  four yields are dropped.
* The engine's one forced initial decision is not a month-end; it uses the data
  up to that date in the same way.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

YIELDS = ["^IRX", "^FVX", "^TNX", "^TYX"]
MATURITIES = [3.0, 60.0, 120.0, 360.0]
NS_DECAY = 0.0609
CREDIT_WINDOW = 252
MIN_OBS = 250
NU = 5.0
STAY_PROB = 0.98
MAX_ITER = 100
TOL = 1e-6
VAR_FLOOR = 1e-6
TILT_HIGH = 0.75
TILT_LOW = 0.25
TRADED = ["TLT", "SHY", "LQD", "IGSB"]


def _rate_observations(prices: pd.DataFrame) -> np.ndarray:
    """Nelson-Siegel level minus the 3-month yield, one value per day."""
    yields = prices[YIELDS].ffill().dropna()
    scaled = NS_DECAY * np.array(MATURITIES)
    slope = (1.0 - np.exp(-scaled)) / scaled
    design = np.column_stack([np.ones(len(MATURITIES)), slope, slope - np.exp(-scaled)])
    values = yields.to_numpy(dtype=float)
    if len(values) == 0:
        return np.empty(0)
    coefs = np.linalg.lstsq(design, values.T, rcond=None)[0]
    return coefs[0] - values[:, 0]


def _credit_observations(prices: pd.DataFrame) -> np.ndarray:
    """Trailing 252-session mean of ln(LQD/IEF) minus its current value."""
    ratio = np.log(prices["LQD"]) - np.log(prices["IEF"])
    spread = ratio.rolling(CREDIT_WINDOW, min_periods=CREDIT_WINDOW).mean() - ratio
    return spread.dropna().to_numpy(dtype=float)


def _densities(x: np.ndarray, mu: np.ndarray, var: np.ndarray) -> np.ndarray:
    """Student-t density of every observation (rows) in every state (columns)."""
    log_const = (
        math.lgamma((NU + 1.0) / 2.0)
        - math.lgamma(NU / 2.0)
        - 0.5 * math.log(NU * math.pi)
    )
    z2 = (x[:, None] - mu[None, :]) ** 2 / var[None, :]
    return np.exp(log_const - 0.5 * np.log(var)[None, :] - 0.5 * (NU + 1.0) * np.log1p(z2 / NU))


def _forward(dens: np.ndarray, init: np.ndarray, trans: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Scaled forward recursion: filtered probabilities and scaling factors."""
    b0 = dens[:, 0].tolist()
    b1 = dens[:, 1].tolist()
    (a00, a01), (a10, a11) = trans.tolist()
    p0 = float(init[0]) * b0[0]
    p1 = float(init[1]) * b1[0]
    total = p0 + p1
    p0, p1 = p0 / total, p1 / total
    alpha = [(p0, p1)]
    scale = [total]
    for t in range(1, len(b0)):
        q0 = (p0 * a00 + p1 * a10) * b0[t]
        q1 = (p0 * a01 + p1 * a11) * b1[t]
        total = q0 + q1
        p0, p1 = q0 / total, q1 / total
        alpha.append((p0, p1))
        scale.append(total)
    return np.array(alpha), np.array(scale)


def _backward(dens: np.ndarray, trans: np.ndarray, scale: np.ndarray) -> np.ndarray:
    """Scaled backward recursion."""
    b0 = dens[:, 0].tolist()
    b1 = dens[:, 1].tolist()
    c = scale.tolist()
    (a00, a01), (a10, a11) = trans.tolist()
    n = len(c)
    beta = [(1.0, 1.0)] * n
    q0, q1 = 1.0, 1.0
    for t in range(n - 2, -1, -1):
        v0 = b0[t + 1] * q0
        v1 = b1[t + 1] * q1
        q0 = (a00 * v0 + a01 * v1) / c[t + 1]
        q1 = (a10 * v0 + a11 * v1) / c[t + 1]
        beta[t] = (q0, q1)
    return np.array(beta)


def _in_high_state(x: np.ndarray) -> bool:
    """Fit the 2-state HMM by EM; True if the last day is in the higher-location state."""
    median = np.median(x)
    groups = [x[x <= median], x[x > median]]
    groups = [g if len(g) > 0 else x for g in groups]
    mu = np.array([g.mean() for g in groups])
    var = np.maximum(np.array([g.var() for g in groups]), VAR_FLOOR)
    trans = np.array([[STAY_PROB, 1.0 - STAY_PROB], [1.0 - STAY_PROB, STAY_PROB]])
    init = np.array([0.5, 0.5])

    previous = -math.inf
    for _ in range(MAX_ITER):
        dens = _densities(x, mu, var)
        alpha, scale = _forward(dens, init, trans)
        loglik = float(np.log(scale).sum())
        if loglik - previous < TOL:
            break
        previous = loglik

        beta = _backward(dens, trans, scale)
        gamma = alpha * beta
        gamma = gamma / gamma.sum(axis=1, keepdims=True)
        xi = trans * (alpha[:-1].T @ (dens[1:] * beta[1:] / scale[1:, None]))

        u = (NU + 1.0) / (NU + (x[:, None] - mu[None, :]) ** 2 / var[None, :])
        weight = gamma * u
        weight_sum = weight.sum(axis=0)
        gamma_sum = gamma.sum(axis=0)
        row_sum = xi.sum(axis=1, keepdims=True)

        mu = np.where(
            weight_sum > 0.0,
            (weight * x[:, None]).sum(axis=0) / np.where(weight_sum > 0.0, weight_sum, 1.0),
            mu,
        )
        var = np.where(
            gamma_sum > 0.0,
            (weight * (x[:, None] - mu[None, :]) ** 2).sum(axis=0)
            / np.where(gamma_sum > 0.0, gamma_sum, 1.0),
            var,
        )
        var = np.maximum(var, VAR_FLOOR)
        trans = np.where(row_sum > 0.0, xi / np.where(row_sum > 0.0, row_sum, 1.0), trans)
        init = gamma[0]

    alpha, _ = _forward(_densities(x, mu, var), init, trans)
    current = 1 if alpha[-1, 1] > alpha[-1, 0] else 0
    return bool(mu[current] > mu[1 - current])


class Strategy(BaseStrategy):
    universe = ["TLT", "SHY", "LQD", "IGSB", "IEF", "^IRX", "^FVX", "^TNX", "^TYX"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        rate_obs = _rate_observations(prices)
        credit_obs = _credit_observations(prices)
        if len(rate_obs) < MIN_OBS or len(credit_obs) < MIN_OBS:
            return {t: 0.25 for t in TRADED}

        long_duration = _in_high_state(rate_obs)
        stress = _in_high_state(credit_obs)

        government = "TLT" if long_duration else "SHY"
        corporate = "LQD" if long_duration else "IGSB"

        target = {t: 0.0 for t in TRADED}
        target[corporate] = TILT_LOW if stress else TILT_HIGH
        target[government] = TILT_HIGH if stress else TILT_LOW
        return target
