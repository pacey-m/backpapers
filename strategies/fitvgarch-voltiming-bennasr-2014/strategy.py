"""Volatility timing with a long-memory, time-varying GARCH (FITVGARCH) forecast.

Paper: Ben Nasr, A., Ajmi, A. N. and Gupta, R. (2014), "Modelling the volatility
of the Dow Jones Islamic Market World Index using a fractionally integrated
time-varying GARCH (FITVGARCH) model", Applied Financial Economics.
doi:10.1080/09603107.2014.920476

Rules (meta.json "rules"):
1. On the last session of each month, take the daily log returns of ACWI,
   multiplied by 100, over all closes available (at most the last 700 sessions).
   Subtract their sample mean to get residuals e_t, t = 1..T. If there are fewer
   than 500 returns, hold no position.
2. Define the fractional-differencing weights delta_1 = d and
   delta_k = delta_(k-1) * (k-1-d) / k, truncated at 500 lags. Squared residuals
   before the sample are set to the sample variance of the residuals.
3. The conditional variance is h_t = omega_t + beta_t * h_(t-1)
   + sum_(k=1..500) delta_k * e2_(t-k) - phi_t * sum_(k=2..500) delta_(k-1) * e2_(t-k)
   + (phi_t - beta_t) * e2_(t-1), where e2 is the squared residual. The initial h
   is the sample variance.
4. Parameters change smoothly over the window:
   G_t = 1 / (1 + exp(-gamma * (t/T - c))), and each of omega_t, beta_t and phi_t
   equals (1 - G_t) times its first-regime value plus G_t times its second-regime
   value. d is constant.
5. Bounds: 0 < d < 1, omega > 0, 0 <= beta < 1, 0 <= phi < 1, 1 <= gamma <= 100,
   0.15 <= c <= 0.85. Any parameter set giving a non-positive h_t is rejected.
6. Estimate by Gaussian quasi-maximum likelihood (minimise the sum of
   log h_t + e2_t / h_t) in two steps. First fit the constant-parameter model
   (d, omega, beta, phi). Then fit the time-varying model, starting with both
   regimes equal to the first-step estimates, gamma = 10 and c = 0.5.
7. Forecast the variance for each of the next 21 sessions, holding omega, beta,
   phi at their values for t = T and replacing unknown future squared residuals
   by their own forecasts.
8. Annualised forecast variance: V = 252 * (mean of the 21 forecasts) / 10000.
9. Target weight in ACWI = min(1.5, 0.06 / (3 * V)), which is mean-variance
   sizing with an assumed 6% expected excess return and risk aversion of 3. The
   weight is never negative. The rest stays in cash.
10. The position is long at all times and only its size changes, so the strategy
    is expected to be essentially never fully out of the market.

Implementation notes
* "At most the last 700 sessions" is read as 700 closes (lookback = 700), so at
  most 699 returns.
* The sample variance uses the n - 1 denominator. The initial h is h_0, so h_1
  already comes from the recursion, with e2_0 equal to the sample variance.
* Optimisation is a deterministic Nelder-Mead in unconstrained space: logistic
  transforms for d, beta, phi, c (rescaled to [0.15, 0.85]) and gamma (rescaled
  to [1, 100]), exp for omega. Step 1 starts at d = 0.4, beta = 0.5, phi = 0.2,
  omega = 0.1 * sample variance. The limits are 500 and 1200 iterations with
  tolerance 1e-6; the best point found is used even without convergence.
* If the sample variance or V is not finite and positive, or no admissible
  parameter set is found, the position is left unchanged.
* Every decision is estimated from scratch; no state is kept between calls.
"""
from __future__ import annotations

import math
from typing import Callable

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "ACWI"
MAX_CLOSES = 700
MIN_RETURNS = 500
TRUNCATION = 500
HORIZON = 21
ANNUAL_SESSIONS = 252.0
EXPECTED_RETURN = 0.06
RISK_AVERSION = 3.0
MAX_WEIGHT = 1.5
GAMMA_MIN, GAMMA_MAX = 1.0, 100.0
C_MIN, C_MAX = 0.15, 0.85
START_D, START_BETA, START_PHI = 0.4, 0.5, 0.2
START_OMEGA_SHARE = 0.1
START_GAMMA, START_C = 10.0, 0.5
ITERATIONS_CONSTANT = 500
ITERATIONS_VARYING = 1200
TOLERANCE = 1e-6
SIMPLEX_STEP = 0.5
TRANSFORM_LIMIT = 30.0
START_CLIP = 1e-4


def _bounded(x: float) -> float:
    return float(min(max(x, -TRANSFORM_LIMIT), TRANSFORM_LIMIT))


def _logistic(x: float) -> float:
    return 1.0 / (1.0 + math.exp(-_bounded(x)))


def _positive(x: float) -> float:
    return math.exp(_bounded(x))


def _logit(p: float) -> float:
    p = min(max(p, START_CLIP), 1.0 - START_CLIP)
    return math.log(p / (1.0 - p))


def _fractional_weights(d: float) -> np.ndarray:
    """delta_1 .. delta_500."""
    k = np.arange(2, TRUNCATION + 1, dtype=float)
    return np.cumprod(np.concatenate(([d], (k - 1.0 - d) / k)))


def _constant_params(x: np.ndarray) -> tuple[float, float, float, float]:
    """(d, omega, beta, phi) from the unconstrained vector."""
    return _logistic(x[0]), _positive(x[1]), _logistic(x[2]), _logistic(x[3])


def _varying_params(
    x: np.ndarray, size: int
) -> tuple[float, np.ndarray, np.ndarray, np.ndarray]:
    """(d, omega_t, beta_t, phi_t) from the unconstrained vector."""
    d = _logistic(x[0])
    gamma = GAMMA_MIN + (GAMMA_MAX - GAMMA_MIN) * _logistic(x[7])
    c = C_MIN + (C_MAX - C_MIN) * _logistic(x[8])
    time = np.arange(1, size + 1, dtype=float) / size
    g = 1.0 / (1.0 + np.exp(-gamma * (time - c)))
    omega = (1.0 - g) * _positive(x[1]) + g * _positive(x[4])
    beta = (1.0 - g) * _logistic(x[2]) + g * _logistic(x[5])
    phi = (1.0 - g) * _logistic(x[3]) + g * _logistic(x[6])
    return d, omega, beta, phi


def _variance_path(
    d: float,
    omega: float | np.ndarray,
    beta: float | np.ndarray,
    phi: float | np.ndarray,
    padded: np.ndarray,
    initial: float,
) -> np.ndarray:
    """h_1 .. h_T. ``padded`` is 500 pre-sample values followed by e2_1 .. e2_T."""
    size = len(padded) - TRUNCATION
    delta = _fractional_weights(d)
    long_sum = np.convolve(padded, delta, mode="valid")[:size]
    shifted_sum = np.convolve(padded, delta[:-1], mode="valid")[:size]
    previous = padded[TRUNCATION - 1:-1]
    drive = omega + long_sum - phi * shifted_sum + (phi - beta) * previous
    h = initial
    path = []
    for term, persistence in zip(drive.tolist(), np.broadcast_to(beta, size).tolist()):
        h = term + persistence * h
        path.append(h)
    return np.array(path)


def _objective(h: np.ndarray, e2: np.ndarray) -> float:
    if not np.all(h > 0.0):
        return math.inf
    value = float(np.sum(np.log(h) + e2 / h))
    return value if math.isfinite(value) else math.inf


def _nelder_mead(
    func: Callable[[np.ndarray], float], start: np.ndarray, max_iterations: int
) -> np.ndarray:
    size = len(start)
    simplex = np.tile(start, (size + 1, 1))
    for i in range(size):
        simplex[i + 1, i] += SIMPLEX_STEP
    values = [func(point) for point in simplex]

    for _ in range(max_iterations):
        order = sorted(range(size + 1), key=lambda i: values[i])
        simplex = simplex[order]
        values = [values[i] for i in order]
        spread = float(np.max(np.abs(simplex[1:] - simplex[0])))
        if values[-1] - values[0] <= TOLERANCE and spread <= TOLERANCE:
            break

        centroid = simplex[:-1].mean(axis=0)
        reflected = centroid + (centroid - simplex[-1])
        reflected_value = func(reflected)
        if reflected_value < values[0]:
            expanded = centroid + 2.0 * (centroid - simplex[-1])
            expanded_value = func(expanded)
            if expanded_value < reflected_value:
                simplex[-1], values[-1] = expanded, expanded_value
            else:
                simplex[-1], values[-1] = reflected, reflected_value
        elif reflected_value < values[-2]:
            simplex[-1], values[-1] = reflected, reflected_value
        else:
            if reflected_value < values[-1]:
                contracted = centroid + 0.5 * (reflected - centroid)
                limit = reflected_value
            else:
                contracted = centroid + 0.5 * (simplex[-1] - centroid)
                limit = values[-1]
            contracted_value = func(contracted)
            if contracted_value < limit:
                simplex[-1], values[-1] = contracted, contracted_value
            else:
                simplex[1:] = simplex[0] + 0.5 * (simplex[1:] - simplex[0])
                values[1:] = [func(point) for point in simplex[1:]]

    best = min(range(size + 1), key=lambda i: values[i])
    return simplex[best].copy()


def _forecast(
    d: float,
    omega: float,
    beta: float,
    phi: float,
    padded: np.ndarray,
    last_h: float,
) -> np.ndarray:
    """Variance forecasts for the next 21 sessions."""
    delta = _fractional_weights(d)
    history = padded.copy()
    h = last_h
    forecasts = []
    for _ in range(HORIZON):
        past = history[-TRUNCATION:][::-1]  # past[k-1] = e2_(t-k)
        h = float(
            omega
            + beta * h
            + np.dot(delta, past)
            - phi * np.dot(delta[:-1], past[1:])
            + (phi - beta) * past[0]
        )
        forecasts.append(h)
        history = np.append(history, h)
    return np.array(forecasts)


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "M"
    lookback = MAX_CLOSES

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[TICKER].dropna().to_numpy(dtype=float)[-MAX_CLOSES:]
        returns = 100.0 * np.diff(np.log(closes))
        size = len(returns)
        if size < MIN_RETURNS:
            return {TICKER: 0.0}

        residuals = returns - returns.mean()
        e2 = residuals ** 2
        sample_var = float(np.var(residuals, ddof=1))
        if not math.isfinite(sample_var) or sample_var <= 0.0:
            return None
        padded = np.concatenate((np.full(TRUNCATION, sample_var), e2))

        def constant_objective(x: np.ndarray) -> float:
            h = _variance_path(*_constant_params(x), padded, sample_var)
            return _objective(h, e2)

        def varying_objective(x: np.ndarray) -> float:
            h = _variance_path(*_varying_params(x, size), padded, sample_var)
            return _objective(h, e2)

        # Step 1: constant parameters.
        start = np.array([
            _logit(START_D),
            math.log(START_OMEGA_SHARE * sample_var),
            _logit(START_BETA),
            _logit(START_PHI),
        ])
        first = _nelder_mead(constant_objective, start, ITERATIONS_CONSTANT)
        d, omega, beta, phi = _constant_params(first)

        # Step 2: both regimes start at the step-1 estimates.
        regime = [math.log(omega), _logit(beta), _logit(phi)]
        start = np.array([
            _logit(d),
            *regime,
            *regime,
            _logit((START_GAMMA - GAMMA_MIN) / (GAMMA_MAX - GAMMA_MIN)),
            _logit((START_C - C_MIN) / (C_MAX - C_MIN)),
        ])
        second = _nelder_mead(varying_objective, start, ITERATIONS_VARYING)

        d, omega_t, beta_t, phi_t = _varying_params(second, size)
        h = _variance_path(d, omega_t, beta_t, phi_t, padded, sample_var)
        if not math.isfinite(_objective(h, e2)):
            return None

        forecasts = _forecast(
            d,
            float(omega_t[-1]),
            float(beta_t[-1]),
            float(phi_t[-1]),
            padded,
            float(h[-1]),
        )
        variance = ANNUAL_SESSIONS * float(forecasts.mean()) / 10000.0
        if not math.isfinite(variance) or variance <= 0.0:
            return None

        weight = min(MAX_WEIGHT, EXPECTED_RETURN / (RISK_AVERSION * variance))
        return {TICKER: float(max(weight, 0.0))}
