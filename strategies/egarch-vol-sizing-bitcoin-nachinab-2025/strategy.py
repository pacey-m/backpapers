"""Bitcoin position sizing with an ARIMA(3,1,3)-EGARCH(3,2) volatility forecast.

Paper: Nachinab, E. B., Adu, A. A., Augustine, A., Mwini, E. D., Adu-Obuobi, M.
and Agyapong, K. S. (2025), "An Exploration of The Volatility Clustering Present
in Bitcoin's Price Data, Comparing The GARCH, EGARCH And GJR-GARCH Models",
International Journal of Latest Technology in Engineering Management & Applied
Science 14(11). doi:10.51583/ijltemas.2025.1411000037

Rules (meta.json "rules"):
1. Trade only BTC-USD, long only. Decide at the close of every UTC calendar day;
   the order fills at the next day's close. The rest of the capital stays in cash.
2. The modelled series is the daily first difference of the closing price in US
   dollars, x(t) = P(t) - P(t-1), using all closes from 2015-01-01 up to the date
   concerned (expanding window).
3. Mean equation: ARIMA(3,1,3) on price, that is an ARMA(3,3) with a constant on
   x(t): x(t) - mu = sum_{i=1..3} phi_i (x(t-i) - mu) + e(t)
   + sum_{j=1..3} theta_j e(t-j).
4. Variance equation on the same shocks e(t): EGARCH with three shock lags and
   two variance lags: ln s2(t) = w + sum_{i=1..3} [a_i z(t-i)
   + g_i (|z(t-i)| - sqrt(2/pi))] + sum_{j=1..2} b_j ln s2(t-j),
   where z = e / sqrt(s2).
5. The mean and variance equations form one model: all parameters are estimated
   together by Gaussian maximum likelihood, with a stationary AR part, an
   invertible MA part and |b_1 + b_2| < 1. Re-estimate once a year on data up to
   31 December of the previous year and keep the parameters fixed during the
   year. Each day, run the residual and variance recursions with those parameters
   over all data up to the decision date.
6. Forecast the next day's standard deviation s(t+1) of the price change in
   dollars, divide it by the decision day's close to get a percentage volatility,
   and annualise with sqrt(365).
7. Bitcoin weight = min(1, 0.40 / annualised forecast volatility). Reset the
   weight every day.

Implementation notes
* x is divided by its standard deviation over the fitting sample before fitting,
  and the same scale is used to filter that year; the forecast is converted back
  to dollars.
* Start of the recursions: pre-sample price-change deviations, residuals and
  shock terms are 0, and pre-sample ln s2 is the log sample variance of the
  scaled fitting sample (which is 0). ln s2 is clipped to [-20, 20].
* Optimiser: BFGS with central finite-difference gradients (all perturbed
  parameter sets run in one vectorised pass), a backtracking line search and a
  fixed iteration limit. Starting values come from a Hannan-Rissanen regression.
  Parameters outside the limits (AR inverse root >= 0.999, MA inverse root
  >= 0.99, |b1 + b2| >= 1) get a large penalty.
* Fits are memoised on the exact fitting sample, because refitting every day is
  too slow. The result depends only on that sample, not on the order of calls.
* If the fit or the forecast is not finite, the position is left unchanged.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
FIRST_CLOSE = pd.Timestamp("2015-01-01")
TARGET_VOL = 0.40
MAX_WEIGHT = 1.0
DAYS_PER_YEAR = 365.0

MEAN_ABS_Z = math.sqrt(2.0 / math.pi)
LOG_VAR_LIMIT = 20.0
AR_ROOT_LIMIT = 0.999
MA_ROOT_LIMIT = 0.99
START_ROOT_LIMIT = 0.98
START_ROOT_TARGET = 0.97
LONG_AR_LAGS = 20
MIN_FIT_ROWS = 100

N_PARAMS = 16  # mu, phi1-3, theta1-3, w, a1-3, g1-3, b1-2
PENALTY = 1e10
MAX_ITERATIONS = 300
DIFF_STEP = 1e-6
GRADIENT_TOL = 1e-6
ARMIJO = 1e-4
MAX_MOVE = 0.5
MIN_STEP = 1e-10


def _recursion(x: list[float], params, exp, upper, lower):
    """Run the mean and variance equations together over ``x``.

    ``params`` holds 16 floats, or 16 equal-length arrays (many parameter sets at
    once). Returns the sum of ln s2 + e^2 / s2 and the next day's ln s2.
    """
    mu, p1, p2, p3, q1, q2, q3, w, a1, a2, a3, g1, g2, g3, b1, b2 = params
    d1 = d2 = d3 = 0.0
    e1 = e2 = e3 = 0.0
    z1 = z2 = z3 = 0.0
    m1 = m2 = m3 = 0.0
    h1 = h2 = 0.0
    total = 0.0
    for value in x:
        h = (w + a1 * z1 + a2 * z2 + a3 * z3 + g1 * m1 + g2 * m2 + g3 * m3
             + b1 * h1 + b2 * h2)
        h = lower(upper(h, LOG_VAR_LIMIT), -LOG_VAR_LIMIT)
        d = value - mu
        e = d - p1 * d1 - p2 * d2 - p3 * d3 - q1 * e1 - q2 * e2 - q3 * e3
        z = e * exp(-0.5 * h)
        total = total + h + z * z
        d1, d2, d3 = d, d1, d2
        e1, e2, e3 = e, e1, e2
        z1, z2, z3 = z, z1, z2
        m1, m2, m3 = abs(z) - MEAN_ABS_Z, m1, m2
        h1, h2 = h, h1
    h_next = (w + a1 * z1 + a2 * z2 + a3 * z3 + g1 * m1 + g2 * m2 + g3 * m3
              + b1 * h1 + b2 * h2)
    h_next = lower(upper(h_next, LOG_VAR_LIMIT), -LOG_VAR_LIMIT)
    return total, h_next


def _largest_root(coefs: np.ndarray) -> float:
    """Largest modulus of the inverse roots of 1 + c1 L + c2 L^2 + c3 L^3."""
    roots = np.roots(np.concatenate(([1.0], coefs)))
    return float(np.max(np.abs(roots), initial=0.0))


def _admissible(point: np.ndarray) -> bool:
    if not np.all(np.isfinite(point)):
        return False
    if abs(point[14] + point[15]) >= 1.0:
        return False
    return (_largest_root(-point[1:4]) < AR_ROOT_LIMIT
            and _largest_root(point[4:7]) < MA_ROOT_LIMIT)


def _loss(x: list[float], point: np.ndarray) -> float:
    """Negative mean Gaussian log-likelihood (without the constant)."""
    if not _admissible(point):
        return PENALTY
    total, _ = _recursion(x, point.tolist(), math.exp, min, max)
    value = 0.5 * total / len(x)
    return value if math.isfinite(value) else PENALTY


def _losses(x: list[float], points: np.ndarray) -> np.ndarray:
    """``_loss`` for every row of ``points`` in one pass."""
    out = np.full(len(points), PENALTY)
    ok = np.array([_admissible(p) for p in points])
    if ok.any():
        with np.errstate(over="ignore", invalid="ignore"):
            total, _ = _recursion(x, points[ok].T, np.exp, np.minimum, np.maximum)
        values = 0.5 * total / len(x)
        out[ok] = np.where(np.isfinite(values), values, PENALTY)
    return out


def _gradient(x: list[float], point: np.ndarray, value: float) -> np.ndarray:
    """Central differences; one-sided where a neighbour breaks the limits."""
    shifts = DIFF_STEP * np.eye(N_PARAMS)
    values = _losses(x, np.vstack((point + shifts, point - shifts)))
    up, down = values[:N_PARAMS], values[N_PARAMS:]
    up_ok, down_ok = up < PENALTY, down < PENALTY
    width = DIFF_STEP * (up_ok.astype(float) + down_ok.astype(float))
    rise = np.where(up_ok, up, value) - np.where(down_ok, down, value)
    return np.where(width > 0.0, rise / np.where(width > 0.0, width, 1.0), 0.0)


def _shrink(coefs: np.ndarray, sign: float) -> np.ndarray:
    """Pull a starting AR (sign -1) or MA (sign +1) polynomial inside the limit."""
    largest = _largest_root(sign * coefs)
    if largest < START_ROOT_LIMIT:
        return coefs
    return coefs * (START_ROOT_TARGET / largest) ** np.arange(1, 4)


def _starting_values(x: np.ndarray) -> np.ndarray:
    """Hannan-Rissanen for the mean equation, fixed values for the variance."""
    n, k = len(x), LONG_AR_LAGS
    long_x = np.column_stack([np.ones(n - k)] + [x[k - i:n - i] for i in range(1, k + 1)])
    proxy = x[k:] - long_x @ np.linalg.lstsq(long_x, x[k:], rcond=None)[0]

    start = k + 3
    design = np.column_stack(
        [np.ones(n - start)]
        + [x[start - i:n - i] for i in range(1, 4)]
        + [proxy[3 - j:len(proxy) - j] for j in range(1, 4)])
    coef = np.linalg.lstsq(design, x[start:], rcond=None)[0]
    residuals = x[start:] - design @ coef

    gap = 1.0 - float(coef[1:4].sum())
    mu = float(coef[0]) / gap if abs(gap) > 1e-6 else float(x.mean())

    point = np.zeros(N_PARAMS)
    point[0] = mu
    point[1:4] = _shrink(coef[1:4], -1.0)
    point[4:7] = _shrink(coef[4:7], 1.0)
    b1, b2 = 0.9, 0.05
    point[7] = (1.0 - b1 - b2) * math.log(float(residuals.var()))
    point[11] = 0.2  # g1
    point[14], point[15] = b1, b2
    return point


def _fit(x: np.ndarray) -> np.ndarray | None:
    """Joint maximum likelihood by BFGS; returns the best point found."""
    series = x.tolist()
    point = _starting_values(x)
    value = _loss(series, point)
    if value >= PENALTY:
        return None
    gradient = _gradient(series, point, value)
    identity = np.eye(N_PARAMS)
    inverse = identity
    fresh = True  # True while the inverse Hessian is still the identity

    for _ in range(MAX_ITERATIONS):
        if np.max(np.abs(gradient)) < GRADIENT_TOL:
            break
        direction = -inverse @ gradient
        slope = float(gradient @ direction)
        if not slope < 0.0:
            inverse, fresh = identity, True
            direction = -gradient
            slope = float(gradient @ direction)

        step = min(1.0, MAX_MOVE / float(np.max(np.abs(direction))))
        accepted = False
        while step > MIN_STEP:
            trial = point + step * direction
            trial_value = _loss(series, trial)
            if trial_value <= value + ARMIJO * step * slope:
                accepted = True
                break
            step *= 0.5
        if not accepted:
            if fresh:
                break
            inverse, fresh = identity, True
            continue

        trial_gradient = _gradient(series, trial, trial_value)
        s = trial - point
        y = trial_gradient - gradient
        sy = float(s @ y)
        if sy > 1e-12:
            if fresh:
                inverse = identity * (sy / float(y @ y))
                fresh = False
            v = identity - np.outer(s, y) / sy
            inverse = v @ inverse @ v.T + np.outer(s, s) / sy
        point, value, gradient = trial, trial_value, trial_gradient

    return point


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 730
    expanding = True

    def __init__(self) -> None:
        # Memo of fits, keyed on the exact fitting sample.
        self._fits: dict[bytes, tuple[list[float], float] | None] = {}

    def _model(self, sample: np.ndarray) -> tuple[list[float], float] | None:
        """(parameters, scale) estimated on ``sample`` (price changes in dollars)."""
        key = sample.tobytes()
        if key not in self._fits:
            model = None
            scale = float(sample.std())
            if math.isfinite(scale) and scale > 0.0:
                point = _fit(sample / scale)
                if point is not None:
                    model = (point.tolist(), scale)
            self._fits[key] = model
        return self._fits[key]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        close = prices[TICKER].dropna()
        close = close[close.index >= FIRST_CLOSE]
        changes = close.diff().iloc[1:]
        sample = changes[changes.index.year < ctx.date.year].to_numpy(dtype=float)
        if len(sample) < MIN_FIT_ROWS:
            return None

        model = self._model(sample)
        if model is None:
            return None
        params, scale = model

        scaled = (changes.to_numpy(dtype=float) / scale).tolist()
        _, log_var = _recursion(scaled, params, math.exp, min, max)
        last_close = float(close.iloc[-1])
        if not math.isfinite(log_var) or not last_close > 0.0:
            return None

        sigma_dollars = math.exp(0.5 * log_var) * scale
        annual_vol = sigma_dollars / last_close * math.sqrt(DAYS_PER_YEAR)
        if not math.isfinite(annual_vol) or annual_vol <= 0.0:
            return None
        return {TICKER: float(min(MAX_WEIGHT, TARGET_VOL / annual_vol))}
