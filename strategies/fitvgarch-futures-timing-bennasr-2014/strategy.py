"""Time-varying FIGARCH volatility timing across non-equity futures.

Paper: Ben Nasr, A., Ajmi, A. N. and Gupta, R. (2014), "Modelling the volatility
of the Dow Jones Islamic Market World Index using a fractionally integrated
time-varying GARCH (FITVGARCH) model", Applied Financial Economics.
doi:10.1080/09603107.2014.920476

Rules (meta.json "rules"):
1. Universe: ZN=F, GC=F, CL=F, HG=F, ZC=F and 6E=F. Decide on the last session
   of each month, separately for each market. The positions are always long or
   zero.
2. Returns: take the market's daily simple returns in percent
   (100 * (P_t / P_{t-1} - 1)) from the available history up to and including the
   decision date (about 700 sessions, missing prices dropped). Subtract their
   mean to get e_1..e_N. If N < 500, the market's weight is 0.
3. FIGARCH(1,d,1) weights, truncated at 250 lags: delta_1 = d;
   lambda_1 = phi - beta + d; for k = 2..250,
   delta_k = delta_{k-1} * (k - 1 - d) / k and
   lambda_k = beta * lambda_{k-1} + ((k - 1 - d) / k - phi) * delta_{k-1}.
4. Candidate parameter sets: every combination of d in {0.2, 0.4, 0.6},
   phi in {0.0, 0.2, 0.4}, beta in {0.2, 0.4, 0.6} and
   m in {0.05, 0.1, 0.2, 0.35, 0.5}, keeping only those whose 250 lambda weights
   are all non-negative. The intercept is a = m * v, where v is the mean of e^2
   over all N returns.
5. For t = 251..N, the candidate's variance is
   h_t = a + sum over k = 1..250 of lambda_k * e^2_{t-k}.
6. Time variation: the model variance is
   (1 - G_t) * h_t(set 1) + G_t * h_t(set 2), with
   G_t = 1 / (1 + exp(-gamma * (s_t - c))) and s_t = (t - 251) / (N - 251),
   which runs from 0 to 1.
7. Fit by Gaussian quasi-likelihood: minimise the sum over t = 251..N of
   ln(h_t) + e^2_t / h_t. First find the best single candidate (set 1 = set 2).
   Then, for each c in {0.25, 0.5, 0.75} and gamma in {10, 50}, start both sets
   at that candidate and do two rounds, each choosing the best set 1 with set 2
   fixed and then the best set 2 with set 1 fixed. Keep the lowest-loss solution
   found, including the constant-parameter one.
8. Forecast: iterate the fitted model 21 sessions ahead, replacing each unknown
   future e^2 with its own variance forecast and holding G at its value for
   s = 1. F is the average of the 21 forecasts, annualised as F * 252 / 10000.
   The market's long-run variance is L = v * 252 / 10000.
9. Weight of each market = (1/6) * (0.10 / sqrt(L)) * min(2, L / F).
10. If the sum of the weights exceeds 2, scale all weights down proportionally so
    that it equals 2. Positions are held until the next month-end. A market with
    a zero or non-finite variance gets weight 0.

Implementation notes
* lookback = 700 sessions, giving at most 699 returns per market.
* A return is dropped if either of its prices is non-positive or if it is not
  finite.
* "G at its value for s = 1" is read as G evaluated at s_t = 1, the end of the
  estimation window, for all 21 forecast steps.
* Candidates are ordered by d, phi, beta, then m (ascending). Ties take the
  first. A later (c, gamma) solution replaces the best one only if its loss is
  strictly lower.
* The non-negativity test and the gross cap allow for floating-point rounding.
* The one forced initial decision is not a month-end; the same calculation is
  applied to the data available then.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LAGS = 250
MIN_RETURNS = 500
D_GRID = (0.2, 0.4, 0.6)
PHI_GRID = (0.0, 0.2, 0.4)
BETA_GRID = (0.2, 0.4, 0.6)
M_GRID = (0.05, 0.1, 0.2, 0.35, 0.5)
C_GRID = (0.25, 0.5, 0.75)
GAMMA_GRID = (10.0, 50.0)
ROUNDS = 2
HORIZON = 21
ANNUALISE = 252.0 / 10000.0
RISK_SHARE = 1.0 / 6.0
TARGET_VOL = 0.10
MAX_MULTIPLE = 2.0
MAX_GROSS = 2.0
ROUNDING = 1e-12


def _figarch_lambdas(d: float, phi: float, beta: float) -> np.ndarray:
    """The first LAGS ARCH(infinity) weights of a FIGARCH(1,d,1) model."""
    lambdas = np.zeros(LAGS)
    delta = d
    lambdas[0] = phi - beta + d
    for k in range(2, LAGS + 1):
        ratio = (k - 1 - d) / k
        lambdas[k - 1] = beta * lambdas[k - 2] + (ratio - phi) * delta
        delta = delta * ratio
    return lambdas


def _candidates() -> tuple[np.ndarray, np.ndarray]:
    """Admissible candidates: lambda matrix (LAGS x n) and intercept multiples (n)."""
    columns = []
    multiples = []
    for d in D_GRID:
        for phi in PHI_GRID:
            for beta in BETA_GRID:
                lambdas = _figarch_lambdas(d, phi, beta)
                if not bool((lambdas >= -ROUNDING).all()):
                    continue
                for m in M_GRID:
                    columns.append(lambdas)
                    multiples.append(m)
    return np.column_stack(columns), np.array(multiples)


LAMBDAS, MULTIPLES = _candidates()


def _losses(variance: np.ndarray, target: np.ndarray) -> np.ndarray:
    """Gaussian quasi-likelihood loss of each column of ``variance``."""
    return (np.log(variance) + target[:, None] / variance).sum(axis=0)


def _fit(squared: np.ndarray, intercepts: np.ndarray) -> tuple[int, int, float]:
    """Fit the model; return (set 1, set 2, G at s = 1)."""
    n = len(squared)
    lag_index = np.arange(LAGS, n)[:, None] - np.arange(1, LAGS + 1)[None, :]
    variances = squared[lag_index] @ LAMBDAS + intercepts
    target = squared[LAGS:]
    transition_time = np.arange(n - LAGS) / (n - LAGS - 1)

    # Constant-parameter solution: set 1 = set 2, so G plays no part.
    constant_losses = _losses(variances, target)
    single = int(np.argmin(constant_losses))
    best_loss = float(constant_losses[single])
    best = (single, single, 0.0)

    for c in C_GRID:
        for gamma in GAMMA_GRID:
            g = 1.0 / (1.0 + np.exp(-gamma * (transition_time - c)))
            first, second = single, single
            loss = math.inf
            for _ in range(ROUNDS):
                trial = (1.0 - g)[:, None] * variances + (g * variances[:, second])[:, None]
                first = int(np.argmin(_losses(trial, target)))
                trial = ((1.0 - g) * variances[:, first])[:, None] + g[:, None] * variances
                trial_losses = _losses(trial, target)
                second = int(np.argmin(trial_losses))
                loss = float(trial_losses[second])
            if loss < best_loss:
                best_loss = loss
                end_g = 1.0 / (1.0 + math.exp(-gamma * (1.0 - c)))
                best = (first, second, end_g)
    return best


def _forecast(squared: np.ndarray, intercepts: np.ndarray,
              first: int, second: int, g: float) -> float:
    """Average variance forecast over the next HORIZON sessions (percent^2)."""
    series = squared[-LAGS:]
    forecasts = []
    for _ in range(HORIZON):
        past = series[::-1][:LAGS]  # lag 1 first
        h_first = intercepts[first] + float(past @ LAMBDAS[:, first])
        h_second = intercepts[second] + float(past @ LAMBDAS[:, second])
        h = (1.0 - g) * h_first + g * h_second
        forecasts.append(h)
        series = np.append(series, h)
    return float(np.mean(forecasts))


def _market_weight(column: pd.Series) -> float:
    """Unscaled portfolio weight of one market (0 if it cannot be estimated)."""
    price = column.dropna().to_numpy(dtype=float)
    if len(price) < 2:
        return 0.0
    previous, current = price[:-1], price[1:]
    positive = (previous > 0.0) & (current > 0.0)
    returns = 100.0 * (current[positive] / previous[positive] - 1.0)
    returns = returns[np.isfinite(returns)]
    if len(returns) < MIN_RETURNS:
        return 0.0

    squared = (returns - returns.mean()) ** 2
    v = float(squared.mean())
    if not math.isfinite(v) or v <= 0.0:
        return 0.0

    intercepts = MULTIPLES * v
    first, second, g = _fit(squared, intercepts)
    forecast = _forecast(squared, intercepts, first, second, g) * ANNUALISE
    long_run = v * ANNUALISE
    if not math.isfinite(forecast) or forecast <= 0.0:
        return 0.0

    return RISK_SHARE * (TARGET_VOL / math.sqrt(long_run)) * min(MAX_MULTIPLE, long_run / forecast)


class Strategy(BaseStrategy):
    universe = ["ZN=F", "GC=F", "CL=F", "HG=F", "ZC=F", "6E=F"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        raw = {t: float(_market_weight(prices[t])) for t in self.universe}
        gross = sum(raw.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross * (1.0 - ROUNDING)
            return {t: w * scale for t, w in raw.items()}
        return raw
