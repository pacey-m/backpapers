"""Jump-GARCH volatility timing on bond, gold, oil and euro futures.

Paper: Pan, Z., Bu, R., Liu, L. and Wang, Y. (2020), "Macroeconomic
fundamentals, jump dynamics and expected volatility", Quantitative Finance.
doi:10.1080/14697688.2020.1736317

Rules (meta.json "rules"):
1. Markets: ZN=F, GC=F, CL=F and 6E=F, each modelled and sized separately.
   Decisions are made every session using closes up to and including that day.
   Daily simple returns r are computed from each market's back-adjusted closes,
   dropping missing values.
2. A market is traded only once it has at least 500 daily returns. Until then
   its weight is 0.
3. Long-run variance for day t: split the 252 returns before day t into 12
   consecutive blocks of 21 returns, with block k=1 the most recent. RV_k is the
   mean squared return in block k. tau_t is the sum over k of w_k * RV_k, where
   w_k is proportional to (1 - k/13)^4 and the weights sum to 1. No return from
   day t or later enters tau_t.
4. Short-run GARCH factor: g_t = (1 - alpha - beta) + alpha * e_{t-1}^2 /
   tau_{t-1} + beta * g_{t-1}, where e = r - mu. mu is the mean return of the
   estimation sample. g starts at 1 on the first day that has a tau.
5. Jump intensity (autoregressive): lambda_t = (1 - rho) * theta + rho *
   lambda_{t-1} + gamma * (E_{t-1}[n] - lambda_{t-1}), starting at theta.
   E_{t-1}[n] is the posterior expected number of jumps on day t-1 after seeing
   its return.
6. Density of day t: a mixture over n = 0..5 jumps. The weight of n is the
   Poisson probability with mean lambda_t. Each component is normal with mean 0
   for e_t and variance tau_t * (g_t * (1 - theta*kappa) + n * kappa). The
   posterior E_t[n] is the sum of n * Poisson * density divided by the sum of
   Poisson * density.
7. Parameters come from a fixed grid: alpha in {0.02, 0.05, 0.10}; beta in
   {0.75, 0.85, 0.89}; theta in {0.02, 0.05, 0.15}; kappa in {2, 5, 10},
   keeping only pairs with theta*kappa <= 0.5; rho in {0.5, 0.9}; gamma in
   {0.1, 0.4}.
8. Estimation is redone once a month for each market. Use only returns up to the
   last session of the previous calendar month, from at most the latest 700
   sessions. Pick the grid point with the highest total log-likelihood over all
   days that have a tau. Keep these parameters and mu for every decision in the
   current month.
9. Daily forecast: run the recursions with the month's parameters from the start
   of the available window (at most 700 sessions) through the decision day. Then
   compute tau, g and lambda for the next session. The forecast daily variance is
   tau * (g * (1 - theta*kappa) + lambda * kappa), and sigma = sqrt(252 * that
   variance).
10. Direction: s = +1 if the mean of the last 252 daily returns up to the
    decision day is positive, -1 if it is negative, and 0 if it is exactly zero.
11. Position: weight = s * 0.25 * 0.15 / sigma. Cap the absolute weight of each
    market at 0.75.
12. If the sum of absolute weights exceeds 2, scale all weights down
    proportionally so that it equals 2. Trade to the new weights every session.
    No other capital is invested.

Implementation notes
* "700 sessions" is read as 700 daily returns.
* lookback = 725 closes: 700 returns ending at the previous month-end are still
  visible on the last session of the current month (at most 23 sessions later).
  The monthly estimate is therefore the same on every day of the month. It is
  recomputed from scratch on each call, so no state is kept.
* The first 252 returns of a window only feed tau. Recursions and likelihood
  start at the 253rd. mu is the mean of all returns in the estimation sample.
* The likelihood omits -0.5*log(2*pi*tau_t), which is the same for every grid
  point, so the chosen parameters are unaffected.
* lambda is floored at 1e-6. Likelihood ties go to the first grid point in
  nested order alpha, beta, theta, kappa, rho, gamma.
* A market with a zero or non-finite tau gets weight 0.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_RETURNS = 500
WINDOW = 700
TAU_BLOCKS = 12
BLOCK_DAYS = 21
TAU_DAYS = TAU_BLOCKS * BLOCK_DAYS
BETA_SHAPE = 4
DIRECTION_DAYS = 252
ANNUAL_DAYS = 252
RISK_SHARE = 0.25
TARGET_VOL = 0.15
MAX_WEIGHT = 0.75
MAX_GROSS = 2.0
LAMBDA_FLOOR = 1e-6
MAX_JUMPS = 5

ALPHAS = (0.02, 0.05, 0.10)
BETAS = (0.75, 0.85, 0.89)
THETAS = (0.02, 0.05, 0.15)
KAPPAS = (2.0, 5.0, 10.0)
RHOS = (0.5, 0.9)
GAMMAS = (0.1, 0.4)
MAX_JUMP_SHARE = 0.5

# One row per parameter combination: alpha, beta, theta, kappa, rho, gamma.
GRID = np.array(
    [
        (alpha, beta, theta, kappa, rho, gamma)
        for alpha in ALPHAS
        for beta in BETAS
        for theta in THETAS
        for kappa in KAPPAS
        for rho in RHOS
        for gamma in GAMMAS
        if theta * kappa <= MAX_JUMP_SHARE
    ]
)

JUMPS = np.arange(MAX_JUMPS + 1, dtype=float)
LOG_FACTORIALS = np.array([math.log(math.factorial(n)) for n in range(MAX_JUMPS + 1)])

# Weight of each lagged squared return in tau (element 0 is the previous day).
_block_weights = (1.0 - np.arange(1, TAU_BLOCKS + 1) / (TAU_BLOCKS + 1)) ** BETA_SHAPE
LAG_WEIGHTS = np.repeat(_block_weights / _block_weights.sum() / BLOCK_DAYS, BLOCK_DAYS)


def _long_run_variance(returns: np.ndarray) -> np.ndarray:
    """tau for return numbers TAU_DAYS .. len(returns); the last is the next session."""
    return np.convolve(returns ** 2, LAG_WEIGHTS, mode="valid")


def _filter(z2: np.ndarray, params: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Run the recursions over z2 = e_t^2 / tau_t for every row of ``params``.

    Returns the log-likelihood (up to a parameter-free constant) and the values
    of g and lambda for the session after the last one in ``z2``.
    """
    alpha, beta, theta, kappa, rho, gamma = params.T
    omega = 1.0 - alpha - beta
    diffusive = 1.0 - theta * kappa
    jump_variance = kappa[:, None] * JUMPS

    g = np.ones(len(params))
    lam = theta.copy()
    loglik = np.zeros(len(params))
    for x in z2:
        variance = (g * diffusive)[:, None] + jump_variance  # in units of tau_t
        log_joint = (
            np.log(lam)[:, None] * JUMPS
            - lam[:, None]
            - LOG_FACTORIALS
            - 0.5 * (np.log(variance) + x / variance)
        )
        top = log_joint.max(axis=1)
        mixture = np.exp(log_joint - top[:, None])
        total = mixture.sum(axis=1)
        loglik += top + np.log(total)
        expected_jumps = (mixture @ JUMPS) / total

        g = omega + alpha * x + beta * g
        lam = np.maximum(
            (1.0 - rho) * theta + rho * lam + gamma * (expected_jumps - lam),
            LAMBDA_FLOOR,
        )
    return loglik, g, lam


def _position(close: pd.Series, month_start: pd.Timestamp) -> float:
    """Signed weight of one market, before the gross exposure limit."""
    returns = close.dropna().pct_change().dropna()
    returns = returns[np.isfinite(returns)]
    if len(returns) < MIN_RETURNS:
        return 0.0

    # Monthly estimation: returns up to the previous month-end only.
    sample = returns[returns.index < month_start].to_numpy(dtype=float)[-WINDOW:]
    if len(sample) <= TAU_DAYS:
        return 0.0
    mu = sample.mean()
    sample_tau = _long_run_variance(sample)
    if not np.all(np.isfinite(sample_tau) & (sample_tau > 0.0)):
        return 0.0
    sample_z2 = (sample[TAU_DAYS:] - mu) ** 2 / sample_tau[:-1]
    loglik = _filter(sample_z2, GRID)[0]
    best = GRID[[int(np.argmax(loglik))]]

    # Daily forecast for the next session.
    recent = returns.to_numpy(dtype=float)[-WINDOW:]
    tau = _long_run_variance(recent)
    if not np.all(np.isfinite(tau) & (tau > 0.0)):
        return 0.0
    z2 = (recent[TAU_DAYS:] - mu) ** 2 / tau[:-1]
    _, g, lam = _filter(z2, best)
    theta = best[0, 2]
    kappa = best[0, 3]
    variance = tau[-1] * (g[0] * (1.0 - theta * kappa) + lam[0] * kappa)
    sigma = math.sqrt(ANNUAL_DAYS * float(variance))
    if not math.isfinite(sigma) or sigma <= 0.0:
        return 0.0

    direction = float(np.sign(recent[-DIRECTION_DAYS:].mean()))
    weight = direction * RISK_SHARE * TARGET_VOL / sigma
    return float(min(max(weight, -MAX_WEIGHT), MAX_WEIGHT))


class Strategy(BaseStrategy):
    universe = ["ZN=F", "GC=F", "CL=F", "6E=F"]
    rebalance = "D"
    lookback = 725

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_start = ctx.date.normalize().replace(day=1)
        target = {t: _position(prices[t], month_start) for t in self.universe}
        gross = sum(abs(w) for w in target.values())
        if gross > MAX_GROSS:
            # The tiny margin keeps rounding from leaving gross above the limit.
            scale = MAX_GROSS / gross * (1.0 - 1e-12)
            target = {t: w * scale for t, w in target.items()}
        return target
