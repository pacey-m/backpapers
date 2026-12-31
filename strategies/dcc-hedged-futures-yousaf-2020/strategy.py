"""DCC-GARCH hedged pairs on equity, Treasury and gold futures.

Paper: Yousaf, I. and Ali, S. (2020), "The COVID-19 outbreak and high frequency
information transmission between major cryptocurrencies: Evidence from the
VAR-DCC-GARCH approach", Borsa Istanbul Review 20, S1-S10.
doi:10.1016/j.bir.2020.10.003

Rules (meta.json "rules"):
1. Markets, in this order: 1 = ES=F, 2 = ZN=F, 3 = GC=F. Use daily simple returns
   of the back-adjusted futures, taken on dates where all three have prices. The
   estimation and filtering use returns only up to the decision date.
2. Mean equation: a three-variable VAR with one lag and a constant,
   r_t = m + Phi r_(t-1) + e_t, fitted by least squares (separate first step).
3. Variance equations, estimated together:
   h_i,t = c_i + sum_j a_ij e_j,t-1^2 + sum_j b_ij h_j,t-1, for i, j = 1..3.
4. Correlations follow Engle's DCC(1,1) on z_i,t = e_i,t / sqrt(h_i,t):
   Q_t = (1 - th1 - th2) Qbar + th1 z_(t-1) z_(t-1)' + th2 Q_(t-1), with
   th1 >= 0, th2 >= 0, th1 + th2 < 1. Qbar is the unconditional correlation
   matrix of z, R_t is Q_t rescaled to a unit diagonal, H_t = D_t R_t D_t.
5. Gaussian quasi-maximum likelihood in two steps (variance parameters, then
   correlation parameters) on the latest 500 daily returns ending on the last
   session of the previous month. Parameters are re-estimated monthly; variances
   and correlations are updated daily with them.
6. Each day after the close, compute H_(t+1) from data through day t. For a pair
   (x, y) the hedge ratio is beta = h_xy / h_yy: long 1 unit of x, short beta
   units of y (a negative beta means y is bought).
7. Pairs are (ES, ZN), (ES, GC), (ZN, GC), one third of NAV each. Net weights:
   ES = 2/3; ZN = (1 - beta_ES,ZN)/3; GC = -(beta_ES,GC + beta_ZN,GC)/3.
8. If the sum of absolute net weights exceeds 2, scale all weights down
   proportionally so that it equals 2. Rebalance daily.

Implementation notes
* "500 daily returns" is read as 500 VAR residuals, which needs 501 returns
  ending at the cut-off. With fewer, all weights are zero.
* No state is kept between calls: the parameters are re-estimated on every call
  from the same month-fixed window, so they are identical within a month.
* Returns are scaled by 100. The variance step is then run on residuals divided
  by their sample standard deviation. This is the same model in other units
  (the spectral radius of A+B is unchanged), but better conditioned.
* h starts at the sample residual variance and Q at Qbar. Qbar comes from the
  estimation window only.
* Variance step: BFGS with analytic gradients and backtracking, from a_ii = 0.05,
  b_ii = 0.90, zero cross terms and c_i = 0.05 * sample variance. c_i > 0 and
  a_ii, b_ii >= 0 hold by parameterisation; cross terms are free; the spectral
  radius of A+B is kept below 0.999.
* Correlation step: coarse grid, then local pattern search.
* h is floored at 1e-6 * sample variance when filtering. If estimation fails
  numerically, the starting parameters are used.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKETS = ["ES=F", "ZN=F", "GC=F"]
N = 3
WINDOW = 500                 # VAR residuals in the estimation window
SCALE = 100.0
H_FLOOR = 1e-6               # in units of the sample residual variance
MAX_RADIUS = 0.999
MAX_ITER = 200
MAX_GROSS = 2.0

START_C = 0.05
START_A = 0.05
START_B = 0.90
START_DCC = (0.05, 0.90)
MAX_DCC_SUM = 0.9999
GRID_TH1 = [0.0, 0.005, 0.01, 0.02, 0.03, 0.05, 0.08, 0.12, 0.2, 0.3]
GRID_TH2 = [0.0, 0.3, 0.5, 0.7, 0.8, 0.85, 0.9, 0.93, 0.95, 0.97, 0.985, 0.995]

# Unique elements of a symmetric 3x3 matrix: the diagonal, then (0,1), (0,2), (1,2).
ROWS = [0, 1, 2, 0, 0, 1]
COLS = [0, 1, 2, 1, 2, 2]
DIAG = [0, 1, 2]


def _linear_filter(drive: np.ndarray, mat: np.ndarray) -> np.ndarray:
    """x_t = mat x_(t-1) + drive_t with x_(-1) = 0, computed by repeated doubling."""
    x = drive.copy()
    power = mat
    step = 1
    while step < len(x):
        x[step:] = x[step:] + x[:-step] @ power.T
        power = power @ power
        step *= 2
    return x


def _unpack(theta: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Free parameters to (c, A, B): c = exp(.), diagonals of A and B are squares."""
    c = np.exp(theta[:N])
    a = theta[N:N + N * N].reshape(N, N).copy()
    b = theta[N + N * N:].reshape(N, N).copy()
    a[DIAG, DIAG] = a[DIAG, DIAG] ** 2
    b[DIAG, DIAG] = b[DIAG, DIAG] ** 2
    return c, a, b


def _start_theta() -> np.ndarray:
    a = np.eye(N) * np.sqrt(START_A)
    b = np.eye(N) * np.sqrt(START_B)
    return np.concatenate([np.full(N, np.log(START_C)), a.ravel(), b.ravel()])


def _variance_path(theta: np.ndarray, u2: np.ndarray) -> np.ndarray:
    c, a, b = _unpack(theta)
    drive = np.ones_like(u2)          # first row: h_0 = sample variance = 1
    drive[1:] = c + u2[:-1] @ a.T
    return _linear_filter(drive, b)


def _variance_objective(theta: np.ndarray, u2: np.ndarray) -> tuple[float, np.ndarray]:
    """Mean of sum_i log h_i + u_i^2 / h_i and its gradient; inf if not admissible."""
    bad = (np.inf, np.zeros_like(theta))
    c, a, b = _unpack(theta)
    total = a + b
    if not (np.all(np.isfinite(total)) and np.all(np.isfinite(c))):
        return bad
    if not np.max(np.abs(np.linalg.eigvals(total))) < MAX_RADIUS:
        return bad
    h = _variance_path(theta, u2)
    if not (np.all(np.isfinite(h)) and np.all(h > H_FLOOR)):
        return bad
    count = len(u2)
    value = float(np.sum(np.log(h) + u2 / h)) / count

    # Adjoint recursion: lam_t = dl_t/dh_t + B' lam_(t+1).
    score = (1.0 / h - u2 / h ** 2) / count
    lam = _linear_filter(score[1:][::-1], b.T)[::-1]
    grad_c = lam.sum(axis=0) * c
    grad_a = lam.T @ u2[:-1]
    grad_b = lam.T @ h[:-1]
    grad_a[DIAG, DIAG] *= 2.0 * theta[N:N + N * N].reshape(N, N)[DIAG, DIAG]
    grad_b[DIAG, DIAG] *= 2.0 * theta[N + N * N:].reshape(N, N)[DIAG, DIAG]
    grad = np.concatenate([grad_c, grad_a.ravel(), grad_b.ravel()])
    if not (np.isfinite(value) and np.all(np.isfinite(grad))):
        return bad
    return value, grad


def _fit_variance(u2: np.ndarray) -> np.ndarray:
    """BFGS with backtracking from the fixed starting point (no warm start)."""
    start = _start_theta()
    x = start
    f, g = _variance_objective(x, u2)
    if not np.isfinite(f):
        return start
    identity = np.eye(len(x))
    inverse = identity
    fresh = True
    for _ in range(MAX_ITER):
        if np.max(np.abs(g)) < 1e-6:
            break
        direction = -(inverse @ g)
        slope = float(g @ direction)
        if not slope < 0.0:
            inverse, fresh = identity, True
            direction = -g
            slope = float(g @ direction)
        step = 1.0
        accepted = False
        for _halving in range(40):
            x_new = x + step * direction
            f_new, g_new = _variance_objective(x_new, u2)
            if f_new <= f + 1e-4 * step * slope:
                accepted = True
                break
            step *= 0.5
        if not accepted:
            if fresh:
                break
            inverse, fresh = identity, True
            continue
        s = x_new - x
        y = g_new - g
        sy = float(s @ y)
        if sy > 1e-12:
            if fresh:
                inverse = identity * (sy / float(y @ y))
                fresh = False
            left = identity - np.outer(s, y) / sy
            inverse = left @ inverse @ left.T + np.outer(s, s) / sy
        x, f, g = x_new, f_new, g_new
    return x


def _dcc_objective(params: np.ndarray, z: np.ndarray, qbar: np.ndarray) -> np.ndarray:
    """Sum of log det R_t + z' R_t^-1 z for each row (th1, th2) of ``params``."""
    th1 = params[:, :1]
    th2 = params[:, 1:]
    qbar_flat = qbar[ROWS, COLS]
    outer = z[:, ROWS] * z[:, COLS]
    q = np.empty((len(z), len(params), len(ROWS)))
    q[0] = qbar_flat
    q[1:] = (1.0 - th1 - th2) * qbar_flat + th1 * outer[:-1][:, None, :]
    power = th2
    step = 1
    while step < len(z):
        q[step:] = q[step:] + power * q[:-step]
        power = power * power
        step *= 2
    a = q[:, :, 3] / np.sqrt(q[:, :, 0] * q[:, :, 1])
    b = q[:, :, 4] / np.sqrt(q[:, :, 0] * q[:, :, 2])
    c = q[:, :, 5] / np.sqrt(q[:, :, 1] * q[:, :, 2])
    z0, z1, z2 = z[:, :1], z[:, 1:2], z[:, 2:3]
    det = 1.0 - a ** 2 - b ** 2 - c ** 2 + 2.0 * a * b * c
    quad = (
        (1.0 - c ** 2) * z0 ** 2 + (1.0 - b ** 2) * z1 ** 2 + (1.0 - a ** 2) * z2 ** 2
        + 2.0 * (b * c - a) * z0 * z1
        + 2.0 * (a * c - b) * z0 * z2
        + 2.0 * (a * b - c) * z1 * z2
    )
    value = np.sum(np.log(det) + quad / det, axis=0)
    valid = np.all(det > 0.0, axis=0) & np.isfinite(value)
    return np.where(valid, value, np.inf)


def _fit_dcc(z: np.ndarray, qbar: np.ndarray) -> tuple[float, float]:
    """Coarse grid over (th1, th2), then a local pattern search."""
    grid = np.array([(t1, t2) for t1 in GRID_TH1 for t2 in GRID_TH2
                     if t1 + t2 <= MAX_DCC_SUM])
    values = _dcc_objective(grid, z, qbar)
    best = int(np.argmin(values))
    if not np.isfinite(values[best]):
        return START_DCC
    point = grid[best]
    value = values[best]
    size = np.array([0.01, 0.04])
    moves = np.array([(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j])
    for _ in range(MAX_ITER):
        if size[0] < 1e-4:
            break
        trial = np.maximum(point + moves * size, 0.0)
        trial = trial[trial.sum(axis=1) <= MAX_DCC_SUM]
        trial_values = _dcc_objective(trial, z, qbar) if len(trial) else np.array([np.inf])
        best = int(np.argmin(trial_values))
        if trial_values[best] < value - 1e-8:
            point, value = trial[best], trial_values[best]
        else:
            size = size * 0.5
    return float(point[0]), float(point[1])


def _forecast_covariance(returns: np.ndarray) -> np.ndarray:
    """H_(t+1) from ``returns``; the first WINDOW + 1 rows are the estimation window."""
    design = np.column_stack([np.ones(len(returns) - 1), returns[:-1]])
    target = returns[1:]
    coef = np.linalg.lstsq(design[:WINDOW], target[:WINDOW], rcond=None)[0]
    resid = target - design @ coef
    scale = np.sqrt(np.mean(resid[:WINDOW] ** 2, axis=0))
    u = resid / scale
    u2 = u ** 2

    try:
        theta = _fit_variance(u2[:WINDOW])
    except np.linalg.LinAlgError:
        theta = _start_theta()
    z = u[:WINDOW] / np.sqrt(_variance_path(theta, u2[:WINDOW]))
    qbar = np.corrcoef(z, rowvar=False)
    th1, th2 = _fit_dcc(z, qbar)

    # Filter from the start of the window through day t, ending one step ahead.
    c, a, b = _unpack(theta)
    h = np.ones(N)
    q = qbar
    for k in range(len(u)):
        shock = u[k] / np.sqrt(h)
        q = (1.0 - th1 - th2) * qbar + th1 * np.outer(shock, shock) + th2 * q
        h = np.maximum(c + a @ u2[k] + b @ h, H_FLOOR)

    q_sd = np.sqrt(np.diag(q))
    corr = q / np.outer(q_sd, q_sd)
    sd = np.sqrt(h) * scale
    return corr * np.outer(sd, sd)


class Strategy(BaseStrategy):
    universe = ["ES=F", "ZN=F", "GC=F"]
    rebalance = "D"
    lookback = 560

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {ticker: 0.0 for ticker in MARKETS}
        joint = prices[MARKETS].dropna()
        returns = joint.pct_change().iloc[1:]
        # Returns up to the last session of the month before the decision date's month.
        before = int((returns.index.to_period("M") < ctx.date.to_period("M")).sum())
        if before < WINDOW + 1:
            return flat
        values = returns.to_numpy(dtype=float)[before - WINDOW - 1:] * SCALE

        with np.errstate(all="ignore"):
            try:
                cov = _forecast_covariance(values)
            except np.linalg.LinAlgError:
                return flat
            es_zn = cov[0, 1] / cov[1, 1]
            es_gc = cov[0, 2] / cov[2, 2]
            zn_gc = cov[1, 2] / cov[2, 2]

        target = np.array([2.0 / 3.0, (1.0 - es_zn) / 3.0, -(es_gc + zn_gc) / 3.0])
        if not np.all(np.isfinite(target)):
            return flat
        gross = float(np.abs(target).sum())
        if gross > MAX_GROSS:
            target = target * ((MAX_GROSS - 1e-12) / gross)
        return {ticker: float(weight) for ticker, weight in zip(MARKETS, target)}
