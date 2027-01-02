"""Copula pairs trading of Bitcoin-cointegrated coins.

Paper: Tadi, M. and Witzany, J. (2025), "Copula-Based Trading of Cointegrated
Cryptocurrency Pairs", Financial Innovation. arXiv:2305.06961

Rules (meta.json "rules"):
1. Use hourly closes (UTC, every day including weekends) of BTC-USD, ETH-USD and
   LTC-USD from 60-minute bars. Decide at every full hour (01:00 to 23:00 and the
   24:00 close). BTC-USD is the reference asset and its weight is always 0.
2. Work in weekly cycles. Each trading week runs from Friday 00:00 UTC to
   Thursday 24:00 UTC (our choice). At its start, estimate everything on the
   formation window of the previous three weeks (the 504 hourly closes ending at
   that Thursday's 24:00 close), and keep the estimates fixed through the week.
3. For each coin i (ETH, LTC), estimate beta_i by least squares without intercept
   of the BTC price on the coin price over the formation window, and define the
   spread S_i = BTC price - beta_i x coin price.
4. Test each spread for a unit root with an augmented Dickey-Fuller test on the
   demeaned formation spread, with no constant or trend and one lagged difference
   (our choice). The spread counts as stationary if the t-statistic of the lagged
   level is below -1.62 (our choice).
5. Trade in a week only if both spreads are stationary; otherwise hold no
   position. The coin whose formation price has the higher Kendall's tau with the
   BTC price is coin 1 (spread S1), the other is coin 2 (spread S2).
6. For each of S1 and S2, fit a Gaussian, a Student-t (location, scale, degrees
   of freedom) and a Cauchy distribution to the formation spread values by
   maximum likelihood, and keep the one with the lowest AIC. u_i = F_i(S_i).
7. On the formation pairs (u1, u2), fit by maximum likelihood: Gaussian,
   Student-t, Clayton, Frank, Gumbel, Joe, BB1, BB6, BB7, BB8, Tawn type 1 and
   Tawn type 2, including the 90, 180 and 270 degree rotations of all except
   Gaussian, Student-t and Frank. Keep the copula with the lowest AIC.
8. At each hourly decision in the trading week, compute S1 and S2 from the latest
   closes with the formation betas, transform them with the fitted marginals, and
   compute h1|2 = P(U1 <= u1 | U2 = u2) and h2|1 = P(U2 <= u2 | U1 = u1).
9. Entry (alpha1 = 0.10): if h1|2 < 0.10 and h2|1 > 0.90, long coin 2 and short
   coin 1. If h1|2 > 0.90 and h2|1 < 0.10, long coin 1 and short coin 2. An
   opposite signal reverses an open position, and a new position may be opened
   after an exit in the same week (our choice).
10. Exit (alpha2 = 0.10): close both legs when |h1|2 - 0.5| < 0.10 and
    |h2|1 - 0.5| < 0.10. Without a signal, leave the positions unchanged.
11. Sizing at entry: let v_i = beta_i x current price of coin i; the absolute
    weight of leg i is v_i / max(v_1, v_2).
12. At the Thursday 24:00 UTC decision that ends a trading week, close any open
    position (our choice).

Implementation notes
* Missing hourly bars are forward-filled. A formation hour is missing if any of
  the three coins has no bar for it; a week with more than 5% missing is skipped.
* A repeated entry signal in the direction already held does not trade.
* The position is read from the signs of ctx.holdings.
* The fitted weekly model is memoised, keyed on the exact formation closes. It is
  a pure function of that key, so it only saves run time (refitting every hour
  would be far too slow) and never changes a result.
* Marginals are fitted on the spread standardised by its median and half
  interquartile range (this shifts every AIC by the same constant). u is clipped
  to [1e-6, 1 - 1e-6].
* Frank with negative theta is the 90 degree rotation of Frank with positive
  theta, and is fitted that way.
* Parameter bounds: rho [-0.999, 0.999]; t copula nu [2.01, 30]; Clayton
  [1e-4, 28]; Gumbel [1, 17]; |Frank| [1e-4, 35]; Joe [1, 30]; BB1 [1e-4, 7] x
  [1, 7]; BB6 [1, 6] x [1, 8]; BB7 [1, 6] x [1e-4, 75]; BB8 [1, 8] x [1e-4, 1];
  Tawn theta [1, 20], asymmetry [1e-6, 1].
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

REFERENCE = "BTC-USD"
COINS = ("ETH-USD", "LTC-USD")
FORMATION_BARS = 504
MAX_MISSING_SHARE = 0.05
ADF_CRITICAL = -1.62
ALPHA_ENTRY = 0.10
ALPHA_EXIT = 0.10
U_MIN = 1e-6
HOUR = 3600
DAY = 86400
FRIDAY = 4

T_GRID = np.linspace(0.0, 9.0, 900)  # asinh(t), for Student-t quantiles

ALL_ROTATIONS = (0, 90, 180, 270)
ONE_PARAMETER = {  # family: (lower, upper, rotations)
    "clayton": (1e-4, 28.0, ALL_ROTATIONS),
    "frank": (1e-4, 35.0, (0, 90)),
    "gumbel": (1.0, 17.0, ALL_ROTATIONS),
    "joe": (1.0, 30.0, ALL_ROTATIONS),
}
TWO_PARAMETER = {  # family: (lower, upper, start values 1, start values 2, steps)
    "bb1": ((1e-4, 1.0), (7.0, 7.0), (0.1, 0.5, 1.5, 3.0), (1.1, 1.5, 2.5, 4.0), (0.3, 0.3)),
    "bb6": ((1.0, 1.0), (6.0, 8.0), (1.1, 1.5, 2.5, 4.0), (1.1, 1.5, 2.5, 4.0), (0.3, 0.3)),
    "bb7": ((1.0, 1e-4), (6.0, 75.0), (1.1, 1.5, 2.5, 4.0), (0.2, 0.8, 2.0, 5.0), (0.3, 0.5)),
    "bb8": ((1.0, 1e-4), (8.0, 1.0), (1.5, 2.5, 4.0, 6.5), (0.3, 0.6, 0.85, 0.98), (0.5, 0.1)),
    "tawn1": ((1.0, 1e-6), (20.0, 1.0), (1.3, 2.0, 3.5, 7.0), (0.2, 0.5, 0.8, 0.98), (0.4, 0.15)),
    "tawn2": ((1.0, 1e-6), (20.0, 1.0), (1.3, 2.0, 3.5, 7.0), (0.2, 0.5, 0.8, 0.98), (0.4, 0.15)),
}


# ---------------------------------------------------------------- optimisers
def _golden(f, lower: float, upper: float, iterations: int) -> tuple[float, float]:
    ratio = (math.sqrt(5.0) - 1.0) / 2.0
    x1 = upper - ratio * (upper - lower)
    x2 = lower + ratio * (upper - lower)
    f1, f2 = f(x1), f(x2)
    for _ in range(iterations):
        if f1 <= f2:
            upper, x2, f2 = x2, x1, f1
            x1 = upper - ratio * (upper - lower)
            f1 = f(x1)
        else:
            lower, x1, f1 = x1, x2, f2
            x2 = lower + ratio * (upper - lower)
            f2 = f(x2)
    return (x1, f1) if f1 <= f2 else (x2, f2)


def _nelder_mead(f, start: list[float], steps: list[float], max_iter: int) -> tuple[np.ndarray, float]:
    size = len(start)
    points = [np.array(start, dtype=float)]
    for i in range(size):
        point = points[0].copy()
        point[i] += steps[i]
        points.append(point)
    values = [f(p) for p in points]
    for _ in range(max_iter):
        order = sorted(range(size + 1), key=lambda i: values[i])
        points = [points[i] for i in order]
        values = [values[i] for i in order]
        if values[-1] - values[0] < 1e-7 and max(float(np.abs(p - points[0]).max()) for p in points[1:]) < 1e-3:
            break
        centre = sum(points[:-1]) / size
        reflected = 2.0 * centre - points[-1]
        f_reflected = f(reflected)
        if f_reflected < values[0]:
            expanded = 3.0 * centre - 2.0 * points[-1]
            f_expanded = f(expanded)
            if f_expanded < f_reflected:
                points[-1], values[-1] = expanded, f_expanded
            else:
                points[-1], values[-1] = reflected, f_reflected
        elif f_reflected < values[-2]:
            points[-1], values[-1] = reflected, f_reflected
        else:
            target = reflected if f_reflected < values[-1] else points[-1]
            contracted = 0.5 * (centre + target)
            f_contracted = f(contracted)
            if f_contracted < min(f_reflected, values[-1]):
                points[-1], values[-1] = contracted, f_contracted
            else:
                points = [points[0]] + [0.5 * (points[0] + p) for p in points[1:]]
                values = [values[0]] + [f(p) for p in points[1:]]
    best = min(range(size + 1), key=lambda i: values[i])
    return points[best], values[best]


# ---------------------------------------------------------- special functions
def _nonzero(x: np.ndarray) -> np.ndarray:
    return np.where(np.abs(x) < 1e-300, 1e-300, x)


def _beta_fraction(a: float, b: float, x: np.ndarray) -> np.ndarray:
    """Continued fraction of the incomplete beta function (Lentz)."""
    c = np.ones_like(x)
    d = 1.0 / _nonzero(1.0 - (a + b) * x / (a + 1.0))
    h = d
    for m in range(1, 300):
        even = m * (b - m) * x / ((a - 1.0 + 2 * m) * (a + 2 * m))
        d = 1.0 / _nonzero(1.0 + even * d)
        c = _nonzero(1.0 + even / c)
        h = h * d * c
        odd = -(a + m) * (a + b + m) * x / ((a + 2 * m) * (a + 1.0 + 2 * m))
        d = 1.0 / _nonzero(1.0 + odd * d)
        c = _nonzero(1.0 + odd / c)
        delta = d * c
        h = h * delta
        if np.abs(delta - 1.0).max() < 1e-12:
            break
    return h


def _t_tail(t: np.ndarray, nu: float) -> np.ndarray:
    """P(T > |t|) for a Student-t variable with nu degrees of freedom."""
    a, b = 0.5 * nu, 0.5
    x = nu / (nu + t * t)
    y = t * t / (nu + t * t)
    with np.errstate(all="ignore"):
        front = np.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * np.log(x) + b * np.log(y))
        direct = x < (a + 1.0) / (a + b + 2.0)
        result = np.empty_like(x)
        if direct.any():
            result[direct] = front[direct] * _beta_fraction(a, b, x[direct]) / a
        other = ~direct
        if other.any():
            result[other] = 1.0 - front[other] * _beta_fraction(b, a, y[other]) / b
    return 0.5 * result


def _t_cdf(t: np.ndarray, nu: float) -> np.ndarray:
    tail = _t_tail(t, nu)
    return np.where(t >= 0.0, 1.0 - tail, tail)


def _t_table(nu: float) -> np.ndarray:
    return -np.log(_t_tail(np.sinh(T_GRID), nu))


def _t_quantile(u: np.ndarray, table: np.ndarray) -> np.ndarray:
    x = np.sinh(np.interp(-np.log(np.minimum(u, 1.0 - u)), table, T_GRID))
    return np.where(u < 0.5, -x, x)


def _normal_cdf(x: np.ndarray) -> np.ndarray:
    return np.array([0.5 * math.erfc(-v / math.sqrt(2.0)) for v in x.tolist()])


def _normal_quantile(u: np.ndarray) -> np.ndarray:
    """Acklam's rational approximation of the standard normal quantile."""
    a = (-39.69683028665376, 220.9460984245205, -275.9285104469687, 138.3577518672690,
         -30.66479806614716, 2.506628277459239)
    b = (-54.47609879822406, 161.5858368580409, -155.6989798598866, 66.80131188771972,
         -13.28068155288572, 1.0)
    c = (-0.007784894002430293, -0.3223964580411365, -2.400758277161838, -2.549732539343734,
         4.374664141464968, 2.938163982698783)
    d = (0.007784695709041462, 0.3224671290700398, 2.445134137142996, 3.754408661907416, 1.0)
    q = u - 0.5
    r = q * q
    central = q * np.polyval(a, r) / np.polyval(b, r)
    s = np.sqrt(-2.0 * np.log(np.minimum(u, 1.0 - u)))
    tail = np.polyval(c, s) / np.polyval(d, s)
    return np.where(np.abs(q) <= 0.47575, central, np.where(q < 0.0, tail, -tail))


def _log1mexp(y: np.ndarray) -> np.ndarray:
    """log(1 - exp(-y)) for y > 0."""
    return np.where(y > 0.693, np.log1p(-np.exp(-y)), np.log(-np.expm1(-y)))


def _logexpm1(x: np.ndarray) -> np.ndarray:
    """log(exp(x) - 1) for x > 0, without overflow."""
    return x + _log1mexp(x)


# ------------------------------------------------------------------- copulas
def _generator(family: str, t: np.ndarray, a: float, b: float):
    """Archimedean generator phi: (log phi, log(-phi'), phi'' / -phi')."""
    if family == "clayton":
        lt = np.log(t)
        return _logexpm1(-a * lt), math.log(a) - (a + 1.0) * lt, (a + 1.0) / t
    if family == "gumbel":
        lt = np.log(t)
        ll = np.log(-lt)
        return a * ll, math.log(a) + (a - 1.0) * ll - lt, (1.0 - (a - 1.0) / lt) / t
    if family == "bb1":
        lt = np.log(t)
        lq = _logexpm1(-a * lt)
        ld = math.log(a * b) + (b - 1.0) * lq - (a + 1.0) * lt
        return b * lq, ld, (a + 1.0 - (b - 1.0) * a / np.expm1(a * lt)) / t
    if family == "bb8":
        lx = np.log1p(-b * t)
        power = np.exp(a * lx)
        w = -np.expm1(a * lx)
        eta = -np.expm1(a * np.log1p(-b))
        ratio = power * -np.expm1(a * np.log1p(-b * (1.0 - t) / (1.0 - b * t))) / eta
        phi = np.where(ratio < 0.5, -np.log1p(-ratio), np.log(eta) - np.log(w))
        ld = math.log(a * b) + (a - 1.0) * lx - np.log(w)
        return np.log(phi), ld, b * (a - 1.0 + power) / ((1.0 - b * t) * w)
    # Joe and the families built on it (BB6, BB7)
    l1 = np.log1p(-t)
    power = np.exp(a * l1)
    w = -np.expm1(a * l1)
    joe = np.where(power < 0.5, -np.log1p(-power), -np.log(w))
    if family == "bb7":
        ld = math.log(a * b) + (a - 1.0) * l1 + (b + 1.0) * joe
        return _logexpm1(b * joe), ld, ((b + 1.0) * a * power / w + a - 1.0) / (1.0 - t)
    ld = math.log(a) + (a - 1.0) * l1 + joe
    ratio2 = (a - 1.0 + power) / ((1.0 - t) * w)
    log_joe = np.log(joe)
    if family == "joe":
        return log_joe, ld, ratio2
    return b * log_joe, math.log(b) + (b - 1.0) * log_joe + ld, (b - 1.0) * np.exp(ld - log_joe) + ratio2


def _inverse_generator(family: str, log_s: np.ndarray, a: float, b: float) -> np.ndarray:
    if family == "clayton":
        return np.exp(-np.logaddexp(0.0, log_s) / a)
    if family == "gumbel":
        return np.exp(-np.exp(log_s / a))
    if family == "bb1":
        return np.exp(-np.logaddexp(0.0, log_s / b) / a)
    if family == "joe":
        return -np.expm1(_log1mexp(np.exp(log_s)) / a)
    if family == "bb6":
        return -np.expm1(_log1mexp(np.exp(log_s / b)) / a)
    if family == "bb7":
        return -np.expm1(_log1mexp(np.logaddexp(0.0, log_s) / b) / a)
    s = np.exp(log_s)  # bb8
    eta = -np.expm1(a * np.log1p(-b))
    e = eta * np.exp(-s)
    inner = np.where(e < 0.5, np.log1p(-e), np.log((1.0 - eta) - eta * np.expm1(-s)))
    return -np.expm1(inner / a) / b


def _copula(family: str, u: np.ndarray, v: np.ndarray, a: float, b: float):
    """Unrotated copula: (log density, P(U<=u | V=v), P(V<=v | U=u))."""
    if family == "frank":
        d = np.exp(-a * u) * -np.expm1(-a * (1.0 - u)) + np.exp(-a * v) * -np.expm1(-a * u)
        log_c = math.log(a) + math.log(-math.expm1(-a)) - a * (u + v) - 2.0 * np.log(d)
        h_uv = np.exp(-a * v) * -np.expm1(-a * u) / d
        h_vu = np.exp(-a * u) * -np.expm1(-a * v) / d
        return log_c, h_uv, h_vu
    if family in ("tawn1", "tawn2"):
        p1, p2 = (b, 1.0) if family == "tawn1" else (1.0, b)
        x, y = -np.log(u), -np.log(v)
        lp, lq = np.log(p1 * x), np.log(p2 * y)
        lm = np.logaddexp(a * lp, a * lq) / a
        m = np.exp(lm)
        gx = np.exp((a - 1.0) * (lp - lm))
        gy = np.exp((a - 1.0) * (lq - lm))
        dx = 1.0 - p1 + p1 * gx
        dy = 1.0 - p2 + p2 * gy
        total = (1.0 - p1) * x + (1.0 - p2) * y + m
        log_c = x + y - total + np.log(dx * dy + (a - 1.0) * p1 * p2 * gx * gy / m)
        return log_c, np.exp(y - total) * dy, np.exp(x - total) * dx
    log_phi_u, ld_u, _ = _generator(family, u, a, b)
    log_phi_v, ld_v, _ = _generator(family, v, a, b)
    c = _inverse_generator(family, np.logaddexp(log_phi_u, log_phi_v), a, b)
    c = np.clip(c, u * v, np.minimum(u, v))
    _, ld_c, ratio_c = _generator(family, c, a, b)
    log_c = ld_u + ld_v - 2.0 * ld_c + np.log(ratio_c)
    return log_c, np.exp(ld_v - ld_c), np.exp(ld_u - ld_c)


def _rotate(u1: np.ndarray, u2: np.ndarray, rotation: int) -> tuple[np.ndarray, np.ndarray]:
    v1 = 1.0 - u1 if rotation in (90, 180) else u1
    v2 = 1.0 - u2 if rotation in (180, 270) else u2
    return v1, v2


def _negative_loglik(log_density: np.ndarray) -> float:
    value = -float(np.sum(log_density))
    return value if math.isfinite(value) else 1e12


def _gaussian_nll(x: np.ndarray, y: np.ndarray, rho: float) -> float:
    q = 1.0 - rho * rho
    return _negative_loglik(-0.5 * math.log(q) - (rho * rho * (x * x + y * y) - 2.0 * rho * x * y) / (2.0 * q))


def _student_nll(x: np.ndarray, y: np.ndarray, rho: float, nu: float) -> float:
    q = 1.0 - rho * rho
    constant = math.lgamma((nu + 2.0) / 2.0) + math.lgamma(nu / 2.0) - 2.0 * math.lgamma((nu + 1.0) / 2.0)
    joint = np.log1p((x * x + y * y - 2.0 * rho * x * y) / (nu * q))
    margins = np.log1p(x * x / nu) + np.log1p(y * y / nu)
    return _negative_loglik(constant - 0.5 * math.log(q) - (nu + 2.0) / 2.0 * joint + (nu + 1.0) / 2.0 * margins)


@dataclass(frozen=True)
class Copula:
    family: str
    rotation: int
    a: float
    b: float
    table: np.ndarray | None = None  # Student-t quantile table

    def conditionals(self, u1: float, u2: float) -> tuple[float, float]:
        """(h1|2, h2|1)."""
        pair = np.array([u1, u2])
        if self.family == "gaussian":
            x, y = _normal_quantile(pair).tolist()
            scale = math.sqrt(1.0 - self.a * self.a)
            h = _normal_cdf(np.array([(x - self.a * y) / scale, (y - self.a * x) / scale]))
            return float(h[0]), float(h[1])
        if self.family == "student":
            rho, nu = self.a, self.b
            x, y = _t_quantile(pair, self.table).tolist()
            z1 = (x - rho * y) / math.sqrt((nu + y * y) * (1.0 - rho * rho) / (nu + 1.0))
            z2 = (y - rho * x) / math.sqrt((nu + x * x) * (1.0 - rho * rho) / (nu + 1.0))
            h = _t_cdf(np.array([z1, z2]), nu + 1.0)
            return float(h[0]), float(h[1])
        v1, v2 = _rotate(pair[:1], pair[1:], self.rotation)
        with np.errstate(all="ignore"):
            _, h12, h21 = _copula(self.family, v1, v2, self.a, self.b)
        first, second = float(h12[0]), float(h21[0])
        if self.rotation in (90, 180):
            first = 1.0 - first
        if self.rotation in (180, 270):
            second = 1.0 - second
        return first, second


def _fit_copula(u1: np.ndarray, u2: np.ndarray) -> Copula:
    """Lowest-AIC copula over all families and rotations."""
    candidates: list[tuple[float, Copula]] = []

    x, y = _normal_quantile(u1), _normal_quantile(u2)
    rho, nll = _golden(lambda r: _gaussian_nll(x, y, r), -0.999, 0.999, 30)
    candidates.append((2.0 + 2.0 * nll, Copula("gaussian", 0, rho, 0.0)))

    def profile(nu: float) -> tuple[float, float, np.ndarray]:
        table = _t_table(nu)
        tx, ty = _t_quantile(u1, table), _t_quantile(u2, table)
        best_rho, best_nll = _golden(lambda r: _student_nll(tx, ty, r, nu), -0.999, 0.999, 26)
        return best_rho, best_nll, table

    nu, _ = _golden(lambda n: profile(n)[1], 2.01, 30.0, 18)
    rho, nll, table = profile(nu)
    candidates.append((4.0 + 2.0 * nll, Copula("student", 0, rho, nu, table)))

    for family, (lower, upper, rotations) in ONE_PARAMETER.items():
        for rotation in rotations:
            v1, v2 = _rotate(u1, u2, rotation)
            theta, nll = _golden(
                lambda t: _negative_loglik(_copula(family, v1, v2, t, 0.0)[0]), lower, upper, 30)
            candidates.append((2.0 + 2.0 * nll, Copula(family, rotation, theta, 0.0)))

    for family, (lower, upper, first, second, steps) in TWO_PARAMETER.items():
        low, high = np.array(lower), np.array(upper)
        for rotation in ALL_ROTATIONS:
            v1, v2 = _rotate(u1, u2, rotation)

            def objective(p: np.ndarray) -> float:
                q = np.minimum(np.maximum(p, low), high)
                value = _negative_loglik(_copula(family, v1, v2, float(q[0]), float(q[1]))[0])
                return value + 1e3 * float(np.abs(p - q).sum())

            grid = [(objective(np.array([s, t])), s, t) for s in first for t in second]
            _, s0, t0 = min(grid)
            step = [steps[0] if s0 + steps[0] <= upper[0] else -steps[0],
                    steps[1] if t0 + steps[1] <= upper[1] else -steps[1]]
            point, _ = _nelder_mead(objective, [s0, t0], step, 120)
            q = np.minimum(np.maximum(point, low), high)
            a, b = float(q[0]), float(q[1])
            nll = _negative_loglik(_copula(family, v1, v2, a, b)[0])
            candidates.append((4.0 + 2.0 * nll, Copula(family, rotation, a, b)))

    return min(candidates, key=lambda item: item[0])[1]


# ----------------------------------------------------------------- marginals
@dataclass(frozen=True)
class Marginal:
    kind: str
    centre: float
    width: float
    loc: float
    scale: float
    nu: float

    def cdf(self, values: np.ndarray) -> np.ndarray:
        y = ((values - self.centre) / self.width - self.loc) / self.scale
        if self.kind == "gaussian":
            u = _normal_cdf(y)
        elif self.kind == "cauchy":
            u = 0.5 + np.arctan(y) / math.pi
        else:
            u = _t_cdf(y, self.nu)
        return np.clip(u, U_MIN, 1.0 - U_MIN)


def _fit_marginal(spread: np.ndarray) -> Marginal:
    """Lowest-AIC of Gaussian, Student-t and Cauchy by maximum likelihood."""
    centre = float(np.median(spread))
    q25, q75 = np.percentile(spread, [25.0, 75.0])
    width = float(q75 - q25) / 2.0
    if width <= 0.0:
        width = float(spread.std())
    z = (spread - centre) / width
    n = len(z)
    z_low, z_high = float(z.min()), float(z.max())

    sd = float(z.std())
    gaussian_nll = 0.5 * n * (math.log(2.0 * math.pi * sd * sd) + 1.0)
    candidates = [(4.0 + 2.0 * gaussian_nll, Marginal("gaussian", centre, width, float(z.mean()), sd, 0.0))]

    low = np.array([z_low, -7.0, math.log(0.5)])
    high = np.array([z_high, 5.0, math.log(200.0)])

    def cauchy(p: np.ndarray) -> float:
        q = np.minimum(np.maximum(p, low[:2]), high[:2])
        loc, scale = float(q[0]), math.exp(float(q[1]))
        value = n * math.log(math.pi * scale) + float(np.log1p(((z - loc) / scale) ** 2).sum())
        return value + 1e3 * float(np.abs(p - q).sum())

    def student(p: np.ndarray) -> float:
        q = np.minimum(np.maximum(p, low), high)
        loc, scale, nu = float(q[0]), math.exp(float(q[1])), math.exp(float(q[2]))
        constant = math.lgamma((nu + 1.0) / 2.0) - math.lgamma(nu / 2.0) - 0.5 * math.log(nu * math.pi)
        value = n * (math.log(scale) - constant) + (nu + 1.0) / 2.0 * float(
            np.log1p(((z - loc) / scale) ** 2 / nu).sum())
        return value + 1e3 * float(np.abs(p - q).sum())

    point, _ = _nelder_mead(cauchy, [0.0, 0.0], [0.5, 0.5], 300)
    q = np.minimum(np.maximum(point, low[:2]), high[:2])
    candidates.append((4.0 + 2.0 * cauchy(q),
                       Marginal("cauchy", centre, width, float(q[0]), math.exp(float(q[1])), 1.0)))

    point, _ = _nelder_mead(student, [0.0, 0.0, math.log(5.0)], [0.5, 0.5, 0.7], 500)
    q = np.minimum(np.maximum(point, low), high)
    candidates.append((6.0 + 2.0 * student(q), Marginal(
        "student", centre, width, float(q[0]), math.exp(float(q[1])), math.exp(float(q[2])))))

    return min(candidates, key=lambda item: item[0])[1]


# ------------------------------------------------------------- weekly model
@dataclass(frozen=True)
class Model:
    first: int  # index in COINS of coin 1
    beta1: float
    beta2: float
    margin1: Marginal
    margin2: Marginal
    copula: Copula


def _is_stationary(spread: np.ndarray) -> bool:
    """ADF with one lagged difference, no constant or trend, on the demeaned spread."""
    x = spread - spread.mean()
    dx = np.diff(x)
    y = dx[1:]
    design = np.column_stack((x[1:-1], dx[:-1]))
    gram = design.T @ design
    det = float(gram[0, 0] * gram[1, 1] - gram[0, 1] * gram[1, 0])
    if not det > 0.0:
        return False
    moment = design.T @ y
    level = float(gram[1, 1] * moment[0] - gram[0, 1] * moment[1]) / det
    lag = float(gram[0, 0] * moment[1] - gram[1, 0] * moment[0]) / det
    residual = y - design @ np.array([level, lag])
    variance = float(residual @ residual) / (len(y) - 2) * float(gram[1, 1]) / det
    if not variance > 0.0:
        return False
    return level / math.sqrt(variance) < ADF_CRITICAL


def _kendall_tau(x: np.ndarray, y: np.ndarray) -> float:
    dx = np.sign(x[:, None] - x[None, :])
    dy = np.sign(y[:, None] - y[None, :])
    scale = math.sqrt(float(np.abs(dx).sum()) * float(np.abs(dy).sum()))
    return float((dx * dy).sum()) / scale if scale > 0.0 else 0.0


def _fit_model(formation: np.ndarray) -> Model | None:
    """``formation``: columns BTC, ETH, LTC. None if the week is not traded."""
    btc = formation[:, 0]
    coins = [formation[:, 1], formation[:, 2]]
    betas = [float(btc @ c) / float(c @ c) for c in coins]
    spreads = [btc - beta * c for beta, c in zip(betas, coins)]
    if not all(_is_stationary(s) for s in spreads):
        return None
    taus = [_kendall_tau(c, btc) for c in coins]
    first = 0 if taus[0] >= taus[1] else 1
    second = 1 - first
    with np.errstate(all="ignore"):
        margin1 = _fit_marginal(spreads[first])
        margin2 = _fit_marginal(spreads[second])
        copula = _fit_copula(margin1.cdf(spreads[first]), margin2.cdf(spreads[second]))
    return Model(first, betas[first], betas[second], margin1, margin2, copula)


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "LTC-USD"]
    rebalance = "I"
    decision_times = [f"{hour:02d}:00" for hour in range(1, 24)] + ["close"]
    bar = "60Min"
    fields = ["close"]
    lookback = 800  # 504 formation bars plus up to 168 bars of the trading week

    def __init__(self) -> None:
        # Pure memo of the last weekly fit: {formation closes: model}.
        self._memo: dict[bytes, Model | None] = {}

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        since_friday = (ctx.date.day_of_week - FRIDAY) % 7
        if since_friday == 6 and ctx.is_close:  # Thursday 24:00: the trading week ends
            return self._flat(ctx)

        index = prices.index
        if index.tz is not None:
            index = index.tz_localize(None)
        times = index.to_numpy().astype("datetime64[s]").astype(np.int64)
        values = prices[self.universe].to_numpy(dtype=float)
        finite = np.isfinite(values) & (values > 0.0)
        rows = np.where(finite, np.arange(len(values))[:, None], 0)
        filled = values[np.maximum.accumulate(rows, axis=0), np.arange(values.shape[1])]

        day = int(np.datetime64(ctx.date.date()).astype("datetime64[s]").astype(np.int64))
        week_start = day - since_friday * DAY
        grid = week_start - HOUR * np.arange(FORMATION_BARS - 1, -1, -1)
        position = np.searchsorted(times, grid, side="right") - 1
        if position[0] < 0:
            return self._flat(ctx)
        present = (times[position] == grid) & finite[position].all(axis=1)
        if FORMATION_BARS - int(present.sum()) > MAX_MISSING_SHARE * FORMATION_BARS:
            return self._flat(ctx)
        formation = filled[position]
        if not (np.isfinite(formation).all() and (formation > 0.0).all()):
            return self._flat(ctx)

        model = self._model(formation)
        if model is None:
            return self._flat(ctx)

        latest = filled[-1]
        btc = float(latest[0])
        name1 = COINS[model.first]
        name2 = COINS[1 - model.first]
        price1 = float(latest[1 + model.first])
        price2 = float(latest[2 - model.first])
        u1 = float(model.margin1.cdf(np.array([btc - model.beta1 * price1]))[0])
        u2 = float(model.margin2.cdf(np.array([btc - model.beta2 * price2]))[0])
        h12, h21 = model.copula.conditionals(u1, u2)

        if h12 < ALPHA_ENTRY and h21 > 1.0 - ALPHA_ENTRY:
            direction = -1.0  # short coin 1, long coin 2
        elif h12 > 1.0 - ALPHA_ENTRY and h21 < ALPHA_ENTRY:
            direction = 1.0  # long coin 1, short coin 2
        elif abs(h12 - 0.5) < ALPHA_EXIT and abs(h21 - 0.5) < ALPHA_EXIT:
            return self._flat(ctx)
        else:
            return None

        held1 = ctx.holdings.get(name1, 0.0)
        held2 = ctx.holdings.get(name2, 0.0)
        if direction * held1 > 0.0 and direction * held2 < 0.0:
            return None  # already open: no rebalancing
        value1 = model.beta1 * price1
        value2 = model.beta2 * price2
        largest = max(value1, value2)
        return {REFERENCE: 0.0,
                name1: float(direction * value1 / largest),
                name2: float(-direction * value2 / largest)}

    def _model(self, formation: np.ndarray) -> Model | None:
        key = formation.tobytes()
        if key not in self._memo:
            model = _fit_model(formation)
            self._memo.clear()
            self._memo[key] = model
        return self._memo[key]

    def _flat(self, ctx: Context) -> dict[str, float] | None:
        """Close everything; no change if nothing is held."""
        if not ctx.holdings:
            return None
        return {ticker: 0.0 for ticker in self.universe}
