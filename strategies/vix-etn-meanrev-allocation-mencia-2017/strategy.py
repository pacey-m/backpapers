"""Daily long/short allocation between short- and mid-term VIX futures (component VIX model).

Paper: Mencía, J. and Sentana, E. (2017), "Volatility-Related Exchange Traded
Assets: An Econometric Investigation", Journal of Business and Economic
Statistics. doi:10.1080/07350015.2016.1216852
(implemented from the February 2015 working paper, CEMFI 1501)

Rules (meta.json "rules"):
1. Trade two assets: VIXY stands for the S&P 500 VIX short-term futures index and
   VIXM for the mid-term index. Each can be long or short. ^VIX is a signal only,
   with weight 0. Let V be the ^VIX close and X = V - 5.386.
2. Component multiplicative error model for X: mu_t = q_t + s_t, with
   q_t = 0.025 + 0.998*q_(t-1) + 0.224*(X_(t-1) - mu_(t-1)) and
   s_t = (0.666 + 0.282)*s_(t-1) + 0.666*(X_(t-1) - mu_(t-1)). Run the recursion
   over all available VIX history up to the decision date d, starting from
   q = 0.025/(1 - 0.998) and s = 0, to obtain q_(d+1), s_(d+1) and mu_(d+1).
3. These mean parameters, the shift 5.386, the risk premium -0.248 and the
   pricing-error figures are held fixed. The unit-mean error e = X/mu has a
   second-order semi-nonparametric Gamma density, proportional to Gamma(nu, psi)
   times (1 + d1*(e/psi) + d2*(e/psi)^2)^2, with psi set so that E[e] = 1. Each
   day, re-estimate nu, d1 and d2 by maximum likelihood on the past e_t = X_t/mu_t
   in the window, leaving out the first 100 sessions. Compute Var(e) from the
   closed-form moments.
4. Price futures under the risk-neutral measure with premium a = -0.248. Set
   psiQ = psi/(1 + a*psi) and dQ_i = d_i*(1 + a*psi)^i, and let k be the mean of
   the error under the resulting GSNP(2) distribution. With A0 = (0.025, 0) and
   A1 = [[0.998 + 0.224*(k-1), 0.224*(k-1)], [0.666*(k-1), 0.666*k + 0.282]], the
   price at t of a future expiring n sessions later is 5.386 + k times the sum of
   the two elements of (I - A1)^-1 (I - A1^(n-1)) A0 + A1^(n-1) (q_(t+1), s_(t+1)).
5. VIX futures settle on the Wednesday 30 days before the third Friday of the
   following month. At decision date d, contract 1 is the first one settling after
   session d+1. Let dr be the sessions strictly after d and before that
   settlement, and dt the sessions from the previous settlement (included) to it
   (excluded). The short-term index holds dr/dt of contract 1 and 1 - dr/dt of
   contract 2. The mid-term index holds dr/dt of contract 4, one unit each of
   contracts 5 and 6, and 1 - dr/dt of contract 7.
6. The model return of index i from d to d+1 is g_i = (holdings times model prices
   at d+1) / (same holdings times model prices at d) - 1. Prices at d+1 depend on
   X_(d+1) = mu_(d+1)*e, so g is linear in e. Today's pricing error eps_i is the
   realised return of the ETF from d-1 to d minus g_i built at d-1, evaluated at
   e_d = X_d/mu_d. The expected return is m = g(e=1) + 0.990*eps. With
   h = g(e=2) - g(e=1), the covariance is O = Sf + Var(e)*h*h'. Sf has daily
   standard deviations 0.019 (short) and 0.012 (mid) and correlation 0.689.
7. Maximise w'm / sqrt(w'Ow) subject to |w_short| + |w_mid| = 1: z = O^-1 m and
   w = z / (|z_short| + |z_mid|). VIXY gets w_short and VIXM gets w_mid. A negative
   weight is a short position. No cash filter, threshold or stop.
8. Recompute and rebalance every session. Always invested, gross exposure 100%.

Implementation notes
* "All available VIX history" is the engine's window (at most 700 sessions). Only
  sessions with a ^VIX value are used.
* All weights are zero if there are fewer than 300 VIX sessions, if VIXY, VIXM or
  ^VIX lacks a close at d or d-1, or if the calculation is not finite.
* The likelihood is maximised over (ln nu, a, b), with d1 = a/nu and d2 = b/nu^2,
  by a deterministic Nelder-Mead from two starts. nu is restricted to [1, 10000].
* dQ_i is computed exactly as written in rule 4.
* The matrix expression in rule 4 is evaluated as the equivalent finite sum of
  powers of A1.
* NYSE holidays (past and future) are computed by rule. Unscheduled closures are
  not modelled. A settlement moves to the preceding session if its Wednesday or
  the related third Friday is a holiday.
"""
from __future__ import annotations

import math
from typing import Callable

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT_ETF = "VIXY"
MID_ETF = "VIXM"
SIGNAL = "^VIX"

# Fixed GSNP(2) estimates from the paper
SHIFT = 5.386
OMEGA = 0.025
RHO_LONG = 0.998
PHI_LONG = 0.224
ALPHA_SHORT = 0.666
BETA_SHORT = 0.282
RISK_PREMIUM = -0.248
ERROR_PERSISTENCE = 0.990
ERROR_SD_SHORT = 0.019
ERROR_SD_MID = 0.012
ERROR_CORR = 0.689

MIN_VIX_SESSIONS = 300
BURN_IN = 100

# Optimiser settings
START_NU = 115.0
START_A = -2.19
START_B = 1.15
MAX_LOG_NU = math.log(1e4)
SIMPLEX_STEP = 0.1
MAX_ITER = 1000
F_TOL = 1e-8
X_TOL = 1e-6
TINY = 1e-300


def _gsnp_sums(nu: float, d1: float, d2: float) -> tuple[float, float, float]:
    """sum_j gamma_j * Gamma(nu+j+n)/Gamma(nu) for n = 0, 1, 2."""
    gamma = np.array([1.0, 2.0 * d1, d1 * d1 + 2.0 * d2, 2.0 * d1 * d2, d2 * d2])
    rising = np.cumprod(np.concatenate(([1.0], nu + np.arange(6.0))))
    return (
        float(gamma @ rising[0:5]),
        float(gamma @ rising[1:6]),
        float(gamma @ rising[2:7]),
    )


def _nelder_mead(func: Callable[[np.ndarray], float], start: np.ndarray) -> tuple[np.ndarray, float]:
    points = [start] + [start + SIMPLEX_STEP * unit for unit in np.eye(len(start))]
    values = [func(p) for p in points]
    for _ in range(MAX_ITER):
        order = sorted(range(len(values)), key=lambda i: values[i])
        points = [points[i] for i in order]
        values = [values[i] for i in order]
        spread = max(float(np.abs(p - points[0]).max()) for p in points[1:])
        if values[-1] - values[0] < F_TOL and spread < X_TOL:
            break
        centroid = sum(points[:-1]) / (len(points) - 1)
        reflected = centroid + (centroid - points[-1])
        f_reflected = func(reflected)
        if f_reflected < values[0]:
            expanded = centroid + 2.0 * (centroid - points[-1])
            f_expanded = func(expanded)
            if f_expanded < f_reflected:
                points[-1], values[-1] = expanded, f_expanded
            else:
                points[-1], values[-1] = reflected, f_reflected
        elif f_reflected < values[-2]:
            points[-1], values[-1] = reflected, f_reflected
        else:
            target = reflected if f_reflected < values[-1] else points[-1]
            contracted = centroid + 0.5 * (target - centroid)
            f_contracted = func(contracted)
            if f_contracted < min(f_reflected, values[-1]):
                points[-1], values[-1] = contracted, f_contracted
            else:
                points = [points[0]] + [points[0] + 0.5 * (p - points[0]) for p in points[1:]]
                values = [values[0]] + [func(p) for p in points[1:]]
    best = min(range(len(values)), key=lambda i: values[i])
    return points[best], values[best]


def _fit_gsnp(errors: np.ndarray) -> tuple[float, float, float] | None:
    """Maximum-likelihood (nu, d1, d2) of the unit-mean GSNP(2) Gamma."""
    count = len(errors)
    variance = float(errors.var())
    if not variance > 0.0:
        return None
    sum_log = float(np.log(errors).sum())
    total = float(errors.sum())

    def negative_loglik(theta: np.ndarray) -> float:
        log_nu, a, b = float(theta[0]), float(theta[1]), float(theta[2])
        if not 0.0 <= log_nu <= MAX_LOG_NU:
            return math.inf
        nu = math.exp(log_nu)
        d1 = a / nu
        d2 = b / (nu * nu)
        norm, first, _ = _gsnp_sums(nu, d1, d2)
        if not (norm > 0.0 and first > 0.0):
            return math.inf
        psi = norm / first
        x = errors / psi
        poly = np.maximum(np.abs(1.0 + x * (d1 + d2 * x)), TINY)
        loglik = (
            (nu - 1.0) * sum_log
            - total / psi
            - count * (math.lgamma(nu) + nu * math.log(psi) + math.log(norm))
            + 2.0 * float(np.log(poly).sum())
        )
        return -loglik if math.isfinite(loglik) else math.inf

    starts = [
        np.array([math.log(START_NU), START_A, START_B]),
        np.array([math.log(1.0 / variance), 0.0, 0.0]),
    ]
    fits = [_nelder_mead(negative_loglik, start) for start in starts]
    theta, value = min(fits, key=lambda fit: fit[1])
    if not math.isfinite(value):
        return None
    nu = math.exp(float(theta[0]))
    return nu, float(theta[1]) / nu, float(theta[2]) / (nu * nu)


def _weekday(day: np.datetime64) -> int:
    """Monday = 0 (1970-01-01 was a Thursday)."""
    return (int(day.astype("int64")) + 3) % 7


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> np.datetime64:
    first = np.datetime64(f"{year}-{month:02d}-01", "D")
    return first + (weekday - _weekday(first)) % 7 + 7 * (n - 1)


def _nearest_weekday(day: np.datetime64) -> np.datetime64:
    """Saturday holidays move to Friday, Sunday holidays to Monday."""
    wd = _weekday(day)
    if wd == 5:
        return day - 1
    if wd == 6:
        return day + 1
    return day


def _easter(year: int) -> np.datetime64:
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    el = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * el) // 451
    month, day = divmod(h + el - 7 * m + 114, 31)
    return np.datetime64(f"{year}-{month:02d}-{day + 1:02d}", "D")


def _nyse_holidays(year: int) -> list[np.datetime64]:
    new_year = np.datetime64(f"{year}-01-01", "D")
    holidays = [
        new_year + 1 if _weekday(new_year) == 6 else new_year,  # no Friday substitute
        _nth_weekday(year, 1, 0, 3),                            # Martin Luther King
        _nth_weekday(year, 2, 0, 3),                            # Washington's Birthday
        _easter(year) - 2,                                      # Good Friday
        _nth_weekday(year, 6, 0, 1) - 7,                        # Memorial Day
        _nearest_weekday(np.datetime64(f"{year}-07-04", "D")),
        _nth_weekday(year, 9, 0, 1),                            # Labor Day
        _nth_weekday(year, 11, 3, 4),                           # Thanksgiving
        _nearest_weekday(np.datetime64(f"{year}-12-25", "D")),
    ]
    if year >= 2022:
        holidays.append(_nearest_weekday(np.datetime64(f"{year}-06-19", "D")))
    return holidays


def _calendar(year: int) -> tuple[np.ndarray, np.ndarray]:
    """NYSE sessions of year-1..year+1 and the positions of the VIX settlements in them."""
    holidays = [day for y in range(year - 1, year + 2) for day in _nyse_holidays(y)]
    days = np.arange(
        np.datetime64(f"{year - 1}-01-01", "D"), np.datetime64(f"{year + 2}-01-01", "D")
    )
    sessions = days[np.is_busday(days, holidays=holidays)]
    positions = []
    for y in range(year - 1, year + 2):
        for month in range(1, 13):
            next_year, next_month = (y + 1, 1) if month == 12 else (y, month + 1)
            friday = _nth_weekday(next_year, next_month, 4, 3)
            wednesday = friday - 30
            position = int(np.searchsorted(sessions, wednesday))
            regular = np.is_busday(wednesday, holidays=holidays) and np.is_busday(
                friday, holidays=holidays
            )
            positions.append(position if regular else position - 1)
    return sessions, np.array(positions)


def _index_holdings(day: np.datetime64) -> tuple[np.ndarray, np.ndarray]:
    """Holdings of contracts 1-7 (rows: short, mid) and their sessions to settlement."""
    sessions, settlements = _calendar(int(str(day)[:4]))
    next_session = int(np.searchsorted(sessions, day, side="right"))
    first = int(np.searchsorted(settlements, next_session, side="right"))
    current = int(settlements[first])
    previous = int(settlements[first - 1])
    fraction = (current - next_session) / (current - previous)
    holdings = np.array(
        [
            [fraction, 1.0 - fraction, 0.0, 0.0, 0.0, 0.0, 0.0],
            [0.0, 0.0, 0.0, fraction, 1.0, 1.0, 1.0 - fraction],
        ]
    )
    to_expiry = settlements[first:first + 7] - next_session + 1
    return holdings, to_expiry


def _price_loadings(k: float, length: int) -> tuple[np.ndarray, np.ndarray]:
    """For m = n-1: constant 1'(sum_{j<m} A1^j) A0 and state loading 1'A1^m."""
    a0 = np.array([OMEGA, 0.0])
    a1 = np.array(
        [
            [RHO_LONG + PHI_LONG * (k - 1.0), PHI_LONG * (k - 1.0)],
            [ALPHA_SHORT * (k - 1.0), ALPHA_SHORT * k + BETA_SHORT],
        ]
    )
    constants = np.zeros(length)
    loadings = np.zeros((length, 2))
    row = np.ones(2)
    constant = 0.0
    for m in range(length):
        constants[m] = constant
        loadings[m] = row
        constant += float(row @ a0)
        row = row @ a1
    return constants, loadings


def _model_returns(day: np.datetime64, q: float, s: float, e: float, k: float) -> np.ndarray:
    """g(day, e): model returns of the (short, mid) indices from day to day+1.

    (q, s) is the state (q_(day+1), s_(day+1)).
    """
    holdings, n = _index_holdings(day)
    constants, loadings = _price_loadings(k, int(n.max()))
    mu = q + s
    state_now = np.array([q, s])
    state_next = np.array(
        [
            OMEGA + RHO_LONG * q + PHI_LONG * mu * (e - 1.0),
            (ALPHA_SHORT + BETA_SHORT) * s + ALPHA_SHORT * mu * (e - 1.0),
        ]
    )
    price_now = SHIFT + k * (constants[n - 1] + loadings[n - 1] @ state_now)
    price_next = SHIFT + k * (constants[n - 2] + loadings[n - 2] @ state_next)
    return (holdings @ price_next) / (holdings @ price_now) - 1.0


class Strategy(BaseStrategy):
    universe = ["VIXY", "VIXM", "^VIX"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {SHORT_ETF: 0.0, MID_ETF: 0.0, SIGNAL: 0.0}

        vix = prices[SIGNAL].dropna().to_numpy(dtype=float)
        if len(vix) < MIN_VIX_SESSIONS:
            return flat
        last_two = prices[[SHORT_ETF, MID_ETF, SIGNAL]].iloc[-2:].to_numpy(dtype=float)
        if not (np.isfinite(last_two).all() and (last_two > 0.0).all()):
            return flat

        # Mean recursion: q[i], s[i] predict x[i]; the last entry is the state for d+1
        x = vix - SHIFT
        q = [OMEGA / (1.0 - RHO_LONG)]
        s = [0.0]
        for value in x.tolist():
            innovation = value - (q[-1] + s[-1])
            q.append(OMEGA + RHO_LONG * q[-1] + PHI_LONG * innovation)
            s.append((ALPHA_SHORT + BETA_SHORT) * s[-1] + ALPHA_SHORT * innovation)
        mu = np.array(q[:-1]) + np.array(s[:-1])
        errors = x / mu

        # Shape of the error distribution
        sample = errors[BURN_IN:]
        sample = sample[np.isfinite(sample) & (sample > 0.0)]
        fit = _fit_gsnp(sample)
        if fit is None:
            return flat
        nu, d1, d2 = fit
        norm, first, second = _gsnp_sums(nu, d1, d2)
        psi = norm / first
        var_e = psi * psi * second / norm - 1.0

        # Risk-neutral mean of the error
        scale = 1.0 + RISK_PREMIUM * psi
        psi_q = psi / scale
        norm_q, first_q, _ = _gsnp_sums(nu, d1 * scale, d2 * scale ** 2)
        k = psi_q * first_q / norm_q
        if not (math.isfinite(var_e) and var_e > 0.0 and math.isfinite(k) and k > 0.0):
            return flat

        today = np.datetime64(prices.index[-1].date(), "D")
        yesterday = np.datetime64(prices.index[-2].date(), "D")

        # Today's pricing error, against the model return built at d-1
        realised = last_two[1, :2] / last_two[0, :2] - 1.0
        eps = realised - _model_returns(yesterday, q[-2], s[-2], float(errors[-1]), k)

        base = _model_returns(today, q[-1], s[-1], 1.0, k)
        h = _model_returns(today, q[-1], s[-1], 2.0, k) - base
        mean = base + ERROR_PERSISTENCE * eps

        cross = ERROR_CORR * ERROR_SD_SHORT * ERROR_SD_MID
        error_cov = np.array([[ERROR_SD_SHORT ** 2, cross], [cross, ERROR_SD_MID ** 2]])
        cov = error_cov + var_e * np.outer(h, h)
        if not (np.isfinite(mean).all() and np.isfinite(cov).all()):
            return flat

        z = np.linalg.solve(cov, mean)
        gross = float(np.abs(z).sum())
        if not (math.isfinite(gross) and gross > 0.0):
            return flat
        return {SHORT_ETF: float(z[0]) / gross, MID_ETF: float(z[1]) / gross, SIGNAL: 0.0}
