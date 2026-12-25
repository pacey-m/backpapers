"""Regime-switching reversion in commodity futures pairs.

Paper: Kumar, P., Sathyajit, R. and Rudin, A. (2023), "Modeling Credit Spreads
through Regime Switching with Gradual Transition", The Journal of Fixed Income.
doi:10.3905/jfi.2023.1.164
(The paper models credit spreads. Applying it to commodity pairs is a transfer.)

Rules (meta.json "rules"):
1. The strategy trades three pairs (A, B): (CL=F, BZ=F), (ZC=F, ZW=F) and
   (GC=F, SI=F). Each pair is modelled and traded separately. It decides on the
   last session of each week.
2. Weekly closes are the last available close of each calendar week up to and
   including the decision date. For each pair, compute the weekly log return of
   A minus the weekly log return of B (from the back-adjusted futures prices),
   and cumulate these differences into a relative-performance series x.
3. Take the last 130 weekly values of x (use all available if fewer, but at
   least 104; otherwise the pair is flat). Fit a linear time trend to them by
   ordinary least squares, and define the spread y as the residual from that
   trend. The trend and the model are re-estimated from scratch at every
   decision date, using only this window.
4. Model the spread as y(t) = c(S_t) + phi * y(t-1) + sigma(S_t) * e(t), where
   e is standard normal and S_t is a hidden two-state Markov chain. The
   autoregressive coefficient phi is common to both states, while the intercept
   c (which sets the state's fair level c/(1-phi)) and the volatility sigma
   differ by state. A regime switch is instantaneous, but the spread moves only
   gradually towards the new fair level.
5. Estimate c(1), c(2), phi, sigma(1), sigma(2) and the 2x2 transition matrix by
   maximum likelihood with the EM algorithm (Hamilton filter and Kim smoother),
   with at most 100 iterations, stopping when the log-likelihood improves by
   less than 0.000001. Keep phi between 0 and 0.99, each probability of staying
   in a state between 0.01 and 0.99, and each state variance at least 0.1 times
   the residual variance of a single-regime AR(1) fit.
6. Forecast next week's spread change: take the filtered state probabilities at
   the last week, multiply them by the transition matrix to get next week's
   state probabilities p(j), and compute forecast change = sum over j of
   p(j) * (c(j) + phi * y(last)) minus y(last). The trend slope is not added to
   the forecast.
7. If the forecast change is positive, go long the pair: weight +1/6 in A and
   -1/6 in B. If it is negative, go short the pair: -1/6 in A and +1/6 in B. If
   it is zero or the estimation fails, the pair is flat.
8. Gross exposure is therefore at most 100% of NAV, with equal notional on both
   legs of each pair. Weights are reset to these targets every week.

Implementation notes
* Weeks end on Friday. A week cut off by the decision date is the current week.
  Weeks in which either leg of a pair has no price are dropped for that pair.
* If either price behind a leg's weekly log return is zero or negative, that
  leg's return is taken as 0.
* The regression uses y(2)..y(N), conditioning on y(1).
* EM starts from a single-regime OLS AR(1) (c, phi, residual std s):
  c(1) = c - s, c(2) = c + s, sigma(1) = 0.7s, sigma(2) = 1.3s, both stay
  probabilities 0.95 and initial state probabilities 0.5/0.5.
* The M-step solves [c(1), c(2), phi] jointly by weighted least squares with
  weights gamma_j(t) / sigma_j^2 (previous sigmas), written in closed form. If
  phi is clipped, each c(j) is the gamma-weighted mean of y(t) - phi*y(t-1).
* The estimation counts as failed (pair flat) if s is essentially zero, a state
  receives no probability mass, or a value is not finite.
* lookback = 660 sessions covers the 131 weekly closes needed for 130 values.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = (("CL=F", "BZ=F"), ("ZC=F", "ZW=F"), ("GC=F", "SI=F"))
LEG_WEIGHT = 1.0 / 6.0
MAX_WEEKS = 130
MIN_WEEKS = 104
MAX_ITER = 100
TOLERANCE = 1e-6
PHI_MIN, PHI_MAX = 0.0, 0.99
STAY_MIN, STAY_MAX = 0.01, 0.99
VAR_FLOOR_RATIO = 0.1
INIT_STAY = 0.95
INIT_SIGMA_SCALE = (0.7, 1.3)
MIN_STD = 1e-10
MIN_MASS = 1e-12


def _clip(value: float, low: float, high: float) -> float:
    return min(max(value, low), high)


def _log_returns(close: np.ndarray) -> np.ndarray:
    previous, current = close[:-1], close[1:]
    valid = (previous > 0.0) & (current > 0.0)
    returns = np.zeros(len(current))
    returns[valid] = np.log(current[valid] / previous[valid])
    return returns


def _detrend(x: np.ndarray) -> np.ndarray:
    time = np.arange(len(x), dtype=float)
    time_dev = time - time.mean()
    x_dev = x - x.mean()
    slope = float(time_dev @ x_dev) / float(time_dev @ time_dev)
    return x_dev - slope * time_dev


def _hamilton_filter(
    y: np.ndarray, z: np.ndarray, params: tuple[float, ...]
) -> tuple[list[float], float] | None:
    """Filtered probabilities of state 1 and the log-likelihood."""
    c1, c2, phi, var1, var2, stay1, stay2, initial1 = params
    error1 = y - c1 - phi * z
    error2 = y - c2 - phi * z
    log1 = -0.5 * (math.log(2.0 * math.pi * var1) + error1 ** 2 / var1)
    log2 = -0.5 * (math.log(2.0 * math.pi * var2) + error2 ** 2 / var2)
    # Scale each step by the larger density to avoid underflow.
    top = np.maximum(log1, log2)
    density1 = np.exp(log1 - top).tolist()
    density2 = np.exp(log2 - top).tolist()
    log_likelihood = float(top.sum())
    filtered: list[float] = []
    predicted = initial1
    for d1, d2 in zip(density1, density2):
        joint1 = predicted * d1
        norm = joint1 + (1.0 - predicted) * d2
        if not norm > 0.0:
            return None
        log_likelihood += math.log(norm)
        prob = joint1 / norm
        filtered.append(prob)
        predicted = prob * stay1 + (1.0 - prob) * (1.0 - stay2)
    if not math.isfinite(log_likelihood):
        return None
    return filtered, log_likelihood


def _em_update(
    y: np.ndarray,
    z: np.ndarray,
    params: tuple[float, ...],
    filtered: list[float],
    var_floor: float,
) -> tuple[float, ...] | None:
    """One Kim smoother pass followed by the M-step."""
    _, _, _, var1, var2, stay1, stay2, _ = params

    smoothed = list(filtered)
    n11 = n12 = n21 = n22 = 0.0
    for t in range(len(filtered) - 2, -1, -1):
        prob = filtered[t]
        predicted = prob * stay1 + (1.0 - prob) * (1.0 - stay2)
        ratio1 = smoothed[t + 1] / predicted
        ratio2 = (1.0 - smoothed[t + 1]) / (1.0 - predicted)
        joint11 = prob * stay1 * ratio1
        joint12 = prob * (1.0 - stay1) * ratio2
        joint21 = (1.0 - prob) * (1.0 - stay2) * ratio1
        joint22 = (1.0 - prob) * stay2 * ratio2
        n11 += joint11
        n12 += joint12
        n21 += joint21
        n22 += joint22
        smoothed[t] = _clip(joint11 + joint12, 0.0, 1.0)

    gamma1 = np.array(smoothed)
    gammas = (gamma1, 1.0 - gamma1)
    means: list[tuple[float, float]] = []
    numerator = 0.0
    denominator = 0.0
    for gamma, var in zip(gammas, (var1, var2)):
        mass = float(gamma.sum())
        if not mass > MIN_MASS:
            return None
        z_mean = float(gamma @ z) / mass
        y_mean = float(gamma @ y) / mass
        means.append((z_mean, y_mean))
        numerator += float(gamma @ ((z - z_mean) * (y - y_mean))) / var
        denominator += float(gamma @ ((z - z_mean) ** 2)) / var
    if not denominator > 0.0 or not n11 + n12 > 0.0 or not n21 + n22 > 0.0:
        return None

    phi = _clip(numerator / denominator, PHI_MIN, PHI_MAX)
    intercepts = [y_mean - phi * z_mean for z_mean, y_mean in means]
    variances = [
        max(float(gamma @ ((y - c - phi * z) ** 2)) / float(gamma.sum()), var_floor)
        for gamma, c in zip(gammas, intercepts)
    ]
    return (
        intercepts[0],
        intercepts[1],
        phi,
        variances[0],
        variances[1],
        _clip(n11 / (n11 + n12), STAY_MIN, STAY_MAX),
        _clip(n22 / (n21 + n22), STAY_MIN, STAY_MAX),
        smoothed[0],
    )


def _forecast_change(spread: np.ndarray) -> float | None:
    """Fit the switching AR(1) and forecast next week's change in the spread."""
    y, z = spread[1:], spread[:-1]

    # Single-regime AR(1) for the starting values and the variance floor.
    z_dev = z - z.mean()
    z_square = float(z_dev @ z_dev)
    if not z_square > 0.0:
        return None
    phi_ols = float(z_dev @ (y - y.mean())) / z_square
    c_ols = float(y.mean()) - phi_ols * float(z.mean())
    residual_var = float(np.mean((y - c_ols - phi_ols * z) ** 2))
    if not math.isfinite(residual_var) or not math.sqrt(residual_var) > MIN_STD:
        return None
    std = math.sqrt(residual_var)
    var_floor = VAR_FLOOR_RATIO * residual_var

    phi = _clip(phi_ols, PHI_MIN, PHI_MAX)
    c = float(y.mean()) - phi * float(z.mean())
    params: tuple[float, ...] = (
        c - std,
        c + std,
        phi,
        max((INIT_SIGMA_SCALE[0] * std) ** 2, var_floor),
        max((INIT_SIGMA_SCALE[1] * std) ** 2, var_floor),
        INIT_STAY,
        INIT_STAY,
        0.5,
    )

    result = _hamilton_filter(y, z, params)
    if result is None:
        return None
    filtered, log_likelihood = result
    for _ in range(MAX_ITER):
        updated = _em_update(y, z, params, filtered, var_floor)
        if updated is None:
            return None
        params = updated
        result = _hamilton_filter(y, z, params)
        if result is None:
            return None
        filtered, new_log_likelihood = result
        improvement = new_log_likelihood - log_likelihood
        log_likelihood = new_log_likelihood
        if improvement < TOLERANCE:
            break

    c1, c2, phi, _, _, stay1, stay2, _ = params
    last = float(spread[-1])
    next1 = filtered[-1] * stay1 + (1.0 - filtered[-1]) * (1.0 - stay2)
    change = next1 * (c1 + phi * last) + (1.0 - next1) * (c2 + phi * last) - last
    return change if math.isfinite(change) else None


class Strategy(BaseStrategy):
    universe = ["CL=F", "BZ=F", "ZC=F", "ZW=F", "GC=F", "SI=F"]
    rebalance = "W"
    lookback = 660

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weekly = prices.groupby(prices.index.to_period("W-FRI")).last()
        target = {ticker: 0.0 for ticker in self.universe}

        for leg_a, leg_b in PAIRS:
            pair = weekly[[leg_a, leg_b]].dropna()
            if len(pair) <= MIN_WEEKS:
                continue
            relative = _log_returns(pair[leg_a].to_numpy(dtype=float)) - _log_returns(
                pair[leg_b].to_numpy(dtype=float)
            )
            x = np.cumsum(relative)[-MAX_WEEKS:]
            change = _forecast_change(_detrend(x))
            if change is None or change == 0.0:
                continue
            side = LEG_WEIGHT if change > 0.0 else -LEG_WEIGHT
            target[leg_a] = side
            target[leg_b] = -side

        return target
