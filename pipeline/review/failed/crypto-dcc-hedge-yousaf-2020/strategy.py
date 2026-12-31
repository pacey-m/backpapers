"""Bitcoin hedged with Ethereum using DCC-GARCH hedge ratios.

Paper: Yousaf, I. and Ali, S. (2020), "The COVID-19 outbreak and high frequency
information transmission between major cryptocurrencies: Evidence from the
VAR-DCC-GARCH approach", Borsa Istanbul Review 20, S1-S10.
doi:10.1016/j.bir.2020.10.003

Rules (meta.json "rules"):
1. Use hourly log returns of BTC-USD, ETH-USD and LTC-USD, taken from the closes
   of 60-minute bars on the 24/7 UTC calendar. Only bars completed at the
   decision time are used.
2. At the first decision of each calendar month, estimate the model parameters on
   the trailing 365 days of hourly returns ending at the last bar before that
   month began. Keep these parameters fixed for the rest of the month.
3. Mean equation: a VAR with one lag on the three returns, with a constant and
   all own and cross lags, estimated by least squares. Its residuals e feed the
   volatility model.
4. Conditional variances: one three-equation system,
   h_i(t) = c_i + sum_j a_ij e_j(t-1)^2 + sum_j b_ij h_j(t-1). The lagged h_j
   come from this same recursion. All 3 constants, 9 ARCH and 9 GARCH terms are
   estimated jointly by Gaussian quasi-maximum likelihood (sum of the three
   log-likelihoods). Cross terms may be negative; each h_i is floored at a small
   positive number.
5. Correlations: Engle's DCC(1,1) on z(t) = e(t) / sqrt(h(t)),
   Q(t) = (1 - theta1 - theta2) Qbar + theta1 z(t-1) z(t-1)' + theta2 Q(t-1),
   theta1, theta2 >= 0 and theta1 + theta2 < 1. Qbar is the unconditional
   correlation of z in the estimation window. R(t) is Q(t) rescaled to a unit
   diagonal. theta1 and theta2 are estimated by quasi-maximum likelihood.
6. At each decision, run the recursions with the month's parameters through the
   latest completed hourly bar and forecast the covariance matrix for the next
   hour. beta = h_BTC,ETH / h_ETH,ETH.
7. Target weights: BTC-USD = +1.0, ETH-USD = -beta, LTC-USD = 0. beta is limited
   to the range 0 to 1.
8. Decide and rebalance to the new target every hour, at 01:00, ..., 23:00 and
   at the 24:00 UTC close.

Implementation notes
* Missing hourly bars are forward-filled (zero return). Returns are multiplied by
  100 before fitting; beta does not depend on the scale.
* With 180 to 365 days of history, the model is estimated on what exists. With
  fewer than 180 days, no position is held.
* The month is that of the session ctx.date, so the 24:00 decision on the last
  day of a month still uses that month's parameters.
* The first return in the estimation window is used only as the VAR lag.
* The recursions start at the beginning of the estimation window, with h at the
  sample residual variance and Q at Qbar. The floor is 1e-4 of each coin's
  sample residual variance and is applied inside the recursion.
* Own ARCH and GARCH terms are kept non-negative by optimising their square
  roots. Parameter vectors with spectral radius of A + B >= 1 are rejected.
* The optimiser is a deterministic BFGS with finite-difference gradients. A fit
  with diagonal A and B (three separate univariate GARCH(1,1) likelihoods) only
  provides the starting values of the joint fit.
* The last fit is memoised. It is reused only when the estimation sample is
  exactly equal to the one it was fitted on, so it never changes an output; it
  only avoids refitting every hour. No warm start from earlier fits.
* lookback = 9600 hourly bars (400 days) covers 365 days before the month start
  plus a full 31-day month.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

COINS = ["BTC-USD", "ETH-USD", "LTC-USD"]
DECISION_TIMES = [f"{hour:02d}:00" for hour in range(1, 24)] + ["close"]
LOOKBACK_BARS = 9600
WINDOW_DAYS = 365
MIN_DAYS = 180
BARS_PER_DAY = 24
RETURN_SCALE = 100.0
FLOOR_FRACTION = 1e-4
START_ARCH = 0.08
START_GARCH = 0.90
START_THETA1 = 0.03
START_THETA2 = 0.95
MIN_BETA = 0.0
MAX_BETA = 1.0

# Optimiser settings
MAX_ITERATIONS = 200
DIFF_STEP = 1e-6
GRAD_TOL = 1e-5
VALUE_TOL = 1e-9
MAX_STALLS = 5
INITIAL_SCALE = 0.01
ARMIJO = 1e-4
LINE_STEPS = np.array([1.0, 0.5, 0.2, 0.05, 0.01, 0.002, 2e-4, 1e-5])

# Positions of the constants and own terms in the 21-parameter vector
DIAGONAL_FREE = np.array([0, 1, 2, 3, 7, 11, 12, 16, 20])
ALL_FREE = np.arange(21)
# Unique elements of a symmetric 3x3 matrix: three variances, then (01, 02, 12)
ROWS = np.array([0, 1, 2, 0, 0, 1])
COLS = np.array([0, 1, 2, 1, 2, 2])

Objective = Callable[[np.ndarray], np.ndarray]


@dataclass(frozen=True)
class Model:
    """One month's parameters and the filtered state at the last estimation bar."""

    coef: np.ndarray    # VAR coefficients, 4 x 3 (constant, then lags)
    const: np.ndarray   # c
    arch: np.ndarray    # A
    garch: np.ndarray   # B
    floor: np.ndarray
    qbar: np.ndarray
    theta1: float
    theta2: float
    last_e: np.ndarray
    last_h: np.ndarray
    last_q: np.ndarray


def _value_and_gradient(
    objective: Objective, x: np.ndarray, free: np.ndarray
) -> tuple[float, np.ndarray]:
    """Central differences in one batch; one-sided next to a rejected region."""
    n = len(free)
    rows = np.arange(n)
    batch = np.tile(x, (2 * n + 1, 1))
    batch[1 + rows, free] += DIFF_STEP
    batch[1 + n + rows, free] -= DIFF_STEP
    values = objective(batch)
    base, up, down = values[0], values[1:n + 1], values[n + 1:]
    up_ok = np.isfinite(up)
    down_ok = np.isfinite(down)
    high = np.where(up_ok, up, base)
    low = np.where(down_ok, down, base)
    width = DIFF_STEP * (up_ok.astype(float) + down_ok.astype(float))
    grad = np.where(width > 0.0, (high - low) / np.where(width > 0.0, width, 1.0), 0.0)
    return float(base), grad


def _minimise(objective: Objective, start: np.ndarray, free: np.ndarray) -> np.ndarray:
    """Deterministic BFGS over the ``free`` entries of ``start``."""
    x = start.copy()
    identity = np.eye(len(free))
    value, grad = _value_and_gradient(objective, x, free)
    inverse = identity * INITIAL_SCALE
    fresh = True
    stalls = 0
    for _ in range(MAX_ITERATIONS):
        if np.max(np.abs(grad)) < GRAD_TOL:
            break
        direction = -(inverse @ grad)
        slope = float(grad @ direction)
        if slope >= 0.0:
            inverse = identity * INITIAL_SCALE
            fresh = True
            direction = -(inverse @ grad)
            slope = float(grad @ direction)
        trials = np.tile(x, (len(LINE_STEPS), 1))
        trials[:, free] += LINE_STEPS[:, None] * direction
        values = objective(trials)
        accepted = values <= value + ARMIJO * LINE_STEPS * slope
        if not accepted.any():
            if fresh:
                break
            inverse = identity * INITIAL_SCALE
            fresh = True
            continue
        new_x = trials[int(np.argmax(accepted))].copy()
        new_value, new_grad = _value_and_gradient(objective, new_x, free)
        s = new_x[free] - x[free]
        y = new_grad - grad
        sy = float(s @ y)
        if sy > 1e-12:
            if fresh:
                inverse = identity * (sy / float(y @ y))
            v = identity - np.outer(s, y) / sy
            inverse = v @ inverse @ v.T + np.outer(s, s) / sy
            fresh = False
        stalls = stalls + 1 if value - new_value < VALUE_TOL else 0
        x, value, grad = new_x, new_value, new_grad
        if stalls >= MAX_STALLS:
            break
    return x


def _unpack(params: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(K, 21) parameter vectors to c (K, 3), A and B (K, 3, 3)."""
    k = params.shape[0]
    const = params[:, :3].copy()
    arch = params[:, 3:12].reshape(k, 3, 3).copy()
    garch = params[:, 12:].reshape(k, 3, 3).copy()
    d = np.arange(3)
    arch[:, d, d] = arch[:, d, d] ** 2
    garch[:, d, d] = garch[:, d, d] ** 2
    return const, arch, garch


def _variance_paths(
    const: np.ndarray, arch: np.ndarray, garch: np.ndarray,
    e2: np.ndarray, h0: np.ndarray, floor: np.ndarray,
) -> np.ndarray:
    """Joint variance recursion for K parameter sets at once: (T, K, 3)."""
    shocks = np.matmul(e2[:-1], arch.transpose(0, 2, 1)) + const[:, None, :]
    drive = shocks.transpose(1, 0, 2)[..., None]
    low = floor[:, None]
    h = np.empty((len(e2), const.shape[0], 3, 1))
    h[0] = h0[:, None]
    for t in range(1, len(e2)):
        h[t] = np.maximum(drive[t - 1] + np.matmul(garch, h[t - 1]), low)
    return h[..., 0]


def _variance_nll(
    params: np.ndarray, e2: np.ndarray, h0: np.ndarray, floor: np.ndarray
) -> np.ndarray:
    """Mean negative Gaussian log-likelihood (summed over coins), per vector."""
    const, arch, garch = _unpack(params)
    radius = np.abs(np.linalg.eigvals(arch + garch)).max(axis=1)
    ok = radius < 1.0
    values = np.full(len(params), np.inf)
    if not ok.any():
        return values
    with np.errstate(over="ignore", invalid="ignore"):
        h = _variance_paths(const[ok], arch[ok], garch[ok], e2, h0, floor)
        nll = 0.5 * np.mean(np.sum(np.log(h) + e2[:, None, :] / h, axis=2), axis=0)
    values[ok] = np.where(np.isfinite(nll), nll, np.inf)
    return values


def _q_path(dev: np.ndarray, qbar_vec: np.ndarray, theta1: float, theta2: float) -> np.ndarray:
    """DCC Q(t) from Q(0) = Qbar, solving the linear recursion by doubling."""
    filtered = dev.copy()
    power = theta2
    lag = 1
    while lag < len(filtered):
        filtered[lag:] += power * filtered[:-lag]
        power = power * power
        lag *= 2
    q = np.tile(qbar_vec, (len(dev), 1))
    q[1:] += theta1 * filtered[:-1]
    return q


def _dcc_nll(params: np.ndarray, z: np.ndarray, qbar_vec: np.ndarray) -> np.ndarray:
    """Mean negative correlation log-likelihood per (sqrt theta1, sqrt theta2)."""
    dev = z[:, ROWS] * z[:, COLS] - qbar_vec
    z1, z2, z3 = z[:, 0], z[:, 1], z[:, 2]
    values = np.full(len(params), np.inf)
    for k in range(len(params)):
        theta1 = float(params[k, 0] ** 2)
        theta2 = float(params[k, 1] ** 2)
        if theta1 + theta2 >= 1.0:
            continue
        q = _q_path(dev, qbar_vec, theta1, theta2)
        r12 = q[:, 3] / np.sqrt(q[:, 0] * q[:, 1])
        r13 = q[:, 4] / np.sqrt(q[:, 0] * q[:, 2])
        r23 = q[:, 5] / np.sqrt(q[:, 1] * q[:, 2])
        det = 1.0 - r12 ** 2 - r13 ** 2 - r23 ** 2 + 2.0 * r12 * r13 * r23
        if not np.all(det > 0.0):
            continue
        quad = (
            (1.0 - r23 ** 2) * z1 ** 2
            + (1.0 - r13 ** 2) * z2 ** 2
            + (1.0 - r12 ** 2) * z3 ** 2
            + 2.0 * (r13 * r23 - r12) * z1 * z2
            + 2.0 * (r12 * r23 - r13) * z1 * z3
            + 2.0 * (r12 * r13 - r23) * z2 * z3
        ) / det
        values[k] = 0.5 * np.mean(np.log(det) + quad)
    return values


def _fit(returns: np.ndarray) -> Model:
    """Estimate the VAR, the joint variance system and the DCC correlations."""
    x = np.column_stack([np.ones(len(returns) - 1), returns[:-1]])
    coef = np.linalg.lstsq(x, returns[1:], rcond=None)[0]
    e = returns[1:] - x @ coef
    e2 = e ** 2
    h0 = e.var(axis=0)
    floor = FLOOR_FRACTION * h0

    def variance_objective(params: np.ndarray) -> np.ndarray:
        return _variance_nll(params, e2, h0, floor)

    start = np.zeros(21)
    start[:3] = h0 * (1.0 - START_ARCH - START_GARCH)
    start[[3, 7, 11]] = np.sqrt(START_ARCH)
    start[[12, 16, 20]] = np.sqrt(START_GARCH)
    univariate = _minimise(variance_objective, start, DIAGONAL_FREE)
    joint = _minimise(variance_objective, univariate, ALL_FREE)
    const, arch, garch = _unpack(joint[None, :])
    h = _variance_paths(const, arch, garch, e2, h0, floor)[:, 0, :]

    z = e / np.sqrt(h)
    qbar = np.corrcoef(z, rowvar=False)
    qbar_vec = qbar[ROWS, COLS]

    def dcc_objective(params: np.ndarray) -> np.ndarray:
        return _dcc_nll(params, z, qbar_vec)

    dcc_start = np.sqrt(np.array([START_THETA1, START_THETA2]))
    dcc = _minimise(dcc_objective, dcc_start, np.arange(2))
    theta1 = float(dcc[0] ** 2)
    theta2 = float(dcc[1] ** 2)

    q_vec = _q_path(z[:, ROWS] * z[:, COLS] - qbar_vec, qbar_vec, theta1, theta2)[-1]
    last_q = np.empty((3, 3))
    last_q[ROWS, COLS] = q_vec
    last_q[COLS, ROWS] = q_vec

    return Model(
        coef=coef, const=const[0], arch=arch[0], garch=garch[0], floor=floor,
        qbar=qbar, theta1=theta1, theta2=theta2,
        last_e=e[-1], last_h=h[-1], last_q=last_q,
    )


def _forecast_beta(model: Model, residuals: np.ndarray) -> float:
    """Filter the bars since the estimation window, then forecast one hour ahead."""
    e, h, q = model.last_e, model.last_h, model.last_q
    weight = 1.0 - model.theta1 - model.theta2

    def step(e_prev: np.ndarray, h_prev: np.ndarray, q_prev: np.ndarray):
        h_new = np.maximum(
            model.const + model.arch @ (e_prev ** 2) + model.garch @ h_prev, model.floor
        )
        z_prev = e_prev / np.sqrt(h_prev)
        q_new = (
            weight * model.qbar
            + model.theta1 * np.outer(z_prev, z_prev)
            + model.theta2 * q_prev
        )
        return h_new, q_new

    for e_new in residuals:
        h, q = step(e, h, q)
        e = e_new
    h_next, q_next = step(e, h, q)
    rho = q_next[0, 1] / np.sqrt(q_next[0, 0] * q_next[1, 1])
    return float(rho * np.sqrt(h_next[0] / h_next[1]))


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "LTC-USD"]
    rebalance = "I"
    lookback = LOOKBACK_BARS
    decision_times = DECISION_TIMES
    bar = "60Min"
    fields = ["close"]

    def __init__(self) -> None:
        # Memo of the latest fit: (estimation sample, model)
        self._memo: tuple[np.ndarray, Model] | None = None

    def _model(self, sample: np.ndarray) -> Model:
        if self._memo is None or not np.array_equal(self._memo[0], sample):
            self._memo = (sample.copy(), _fit(sample))
        return self._memo[1]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[COINS].set_axis(prices.index.ceil("h"))
        grid = pd.date_range(closes.index[0], closes.index[-1], freq="h")
        closes = closes.reindex(grid).ffill().dropna()
        if len(closes) <= MIN_DAYS * BARS_PER_DAY:
            return {}

        returns = RETURN_SCALE * np.diff(np.log(closes.to_numpy(dtype=float)), axis=0)
        times = closes.index[1:]
        month_start = pd.Timestamp(
            year=ctx.date.year, month=ctx.date.month, day=1, tz=times.tz
        )
        first = int(times.searchsorted(month_start - pd.Timedelta(days=WINDOW_DAYS), side="right"))
        end = int(times.searchsorted(month_start, side="right"))
        if end - first < MIN_DAYS * BARS_PER_DAY:
            return {}

        model = self._model(returns[first:end])
        lagged = returns[end - 1:-1]
        residuals = returns[end:] - (model.coef[0] + lagged[: len(returns) - end] @ model.coef[1:])
        beta = _forecast_beta(model, residuals)
        if not np.isfinite(beta):
            return {}
        beta = min(max(beta, MIN_BETA), MAX_BETA)
        return {"BTC-USD": 1.0, "ETH-USD": -beta, "LTC-USD": 0.0}
