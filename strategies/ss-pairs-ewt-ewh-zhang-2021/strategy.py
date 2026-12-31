"""Pairs trading with a heteroskedastic state-space spread.

Paper: Zhang, G. (2021), "Pairs trading with general state space models",
Quantitative Finance. doi:10.1080/14697688.2021.1890806 (arXiv:2005.09794)

Rules (meta.json "rules"):
1. Trade 47 pairs, each written (A, B): (PEP, KO); (EWT, EWH); the 10 pairs among
   the large banks JPM, BAC, WFC, C, USB; the 10 pairs among the small banks CPF,
   BANC, CUBI, NBHC, FCF; and the 25 pairs of one large bank (A) with one small
   bank (B). Within a group, A is the ticker listed first above. Signals use daily
   adjusted closing prices in levels, not logs.
2. Model per pair: P_A,t = gamma * P_B,t + x_t + e_t, with e_t ~ N(0, s2). The
   hidden spread follows x_t+1 = th0 + th1 * x_t + sqrt(th2 + th3 * x_t^2) *
   eta_t+1, with eta standard normal. No separate intercept in the price equation.
3. Once a year, estimate (gamma, s2, th0, th1, th2, th3) for each pair by maximum
   likelihood of the filter's one-step-ahead prediction errors. Use the 440
   sessions ending on the last session of the previous calendar year, and keep the
   parameters fixed for the whole current year. Constraints: |th1| < 1, s2 > 0,
   th2 > 0, th3 >= 0.
4. Filter the spread daily from the first session of the estimation window to the
   decision date. Predict c = th0 + th1*b and Q = th1^2*P + th2 + th3*(b^2 + P).
   Then V = Q + s2, K = Q/V, b = c + K*(P_A - gamma*P_B - c), P = Q - K^2*V.
   Start with b equal to the first observed P_A - gamma*P_B and P = s2.
5. The spread's mean is C = th0/(1 - th1). Bands: U_t = C + u*sd_t and
   L_t = C + l*sd_t, where sd_t = sqrt(th2 + th3 * b_(t-1)^2), u > 0 and l < 0.
6. At each yearly estimation, choose u from 0.1, ..., 2.5 and l from -2.5, ...,
   -0.1 by Monte Carlo: simulate the fitted spread equation for 1,000 days,
   starting at C, on 1,000 paths with a fixed seed, apply the entry and exit
   rules, and pick the highest average cumulative profit in spread units.
7. Inside that simulation only, deduct 0.002*(P_A + |gamma|*P_B) spread units per
   completed round trip, at the last prices of the estimation window.
8. Entry, only when flat. Short the spread when b_(t-1) > U_(t-1) and
   C < b_t <= U_t. Long when b_(t-1) < L_(t-1) and L_t <= b_t < C.
9. Exit a short when b_t <= C, or when b_(t-1) <= U_(t-1) and b_t > U_t. Exit a
   long when b_t >= C, or when b_(t-1) >= L_(t-1) and b_t < L_t. Otherwise hold.
   All open trades are closed at a yearly re-estimation; each pair starts flat.
10. A short spread (d = -1) sells A and buys B; a long spread (d = +1) does the
    reverse. w_A = d*(2/47)*P_A/(P_A + |gamma|*P_B) and
    w_B = -d*(2/47)*gamma*P_B/(P_A + |gamma|*P_B), with prices from the entry
    signal date, held constant until exit.
11. A ticker's weight is the sum of its legs across all open pairs. Flat pairs
    contribute nothing.

Implementation notes
* Likelihood: vectorised Nelder-Mead over all pairs, three starting points and
  two restarts, fixed iteration counts. th1 = tanh(z); the variances are exp(z)
  (so th3 is positive and can be arbitrarily close to 0). The search uses the
  spread mean in place of th0, which is the same model, better conditioned.
* Monte Carlo draws come from a fixed-seed SplitMix64 generator with Box-Muller.
  All pairs and thresholds share the same draws.
* A short can only be open above C and a long only below it, so u and l are
  chosen separately. A short is open exactly when 0 < z_t <= u < (highest z of the
  current run above the mean), with z = (b - C)/sd; longs mirror this.
* A trade still open on simulated day 1,000 is marked to the last value and
  charged the cost. Ties go to the smallest |u| or |l|.
* A pair is skipped for the year if a price is missing in its estimation window.
  With fewer than 440 sessions before the current year, nothing is held.
* A ticker is traded only when its summed target changes (None keeps it). On the
  first session of a year every ticker is sent.
* Signals use daily closes; the engine trades at the next session's close.
* The yearly calibration is memoised, keyed on the exact estimation-window
  prices, purely for speed: the result is the same as recomputing it.
"""
from __future__ import annotations

import math
from typing import Callable

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LARGE = ["JPM", "BAC", "WFC", "C", "USB"]
SMALL = ["CPF", "BANC", "CUBI", "NBHC", "FCF"]
TICKERS = ["PEP", "KO", "EWT", "EWH"] + LARGE + SMALL
PAIRS = (
    [("PEP", "KO"), ("EWT", "EWH")]
    + [(a, b) for i, a in enumerate(LARGE) for b in LARGE[i + 1:]]
    + [(a, b) for i, a in enumerate(SMALL) for b in SMALL[i + 1:]]
    + [(a, b) for a in LARGE for b in SMALL]
)
IDX_A = np.array([TICKERS.index(a) for a, _ in PAIRS])
IDX_B = np.array([TICKERS.index(b) for _, b in PAIRS])
SLICE = 2.0 / len(PAIRS)

EST_SESSIONS = 440
THRESHOLDS = np.arange(1, 26) / 10.0
SIM_DAYS = 1000
SIM_PATHS = 1000
SIM_SEED = 20210101
ROUND_TRIP_COST = 0.002
ITERATIONS = 500

# Memo of yearly calibrations: {estimation-window bytes: parameters and bands}.
_CALIBRATIONS: dict[bytes, dict[str, np.ndarray]] = {}


def _kalman(
    y: np.ndarray, s2: np.ndarray, th0: np.ndarray, th1: np.ndarray,
    th2: np.ndarray, th3: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Filtered spread (sessions x pairs) and negative log-likelihood per column."""
    path = np.empty_like(y)
    b = y[0]
    path[0] = b
    p = s2
    total = np.zeros(y.shape[1])
    for t in range(1, y.shape[0]):
        c = th0 + th1 * b
        q = th1 * th1 * p + th2 + th3 * (b * b + p)
        v = q + s2
        k = q / v
        err = y[t] - c
        total += np.log(v) + err * err / v
        b = c + k * err
        p = k * s2  # equals Q - K^2 * V, without cancellation error
        path[t] = b
    return path, np.where(np.isfinite(total), 0.5 * total, np.inf)


def _unpack(z: np.ndarray, mean_b: np.ndarray) -> tuple[np.ndarray, ...]:
    """Search coordinates to (gamma, s2, th0, th1, th2, th3)."""
    gamma = z[0]
    mean_spread = z[1] - gamma * mean_b
    th1 = np.tanh(np.clip(z[2], -7.0, 7.0))
    s2 = np.exp(np.clip(z[3], -30.0, 15.0))
    th2 = np.exp(np.clip(z[4], -30.0, 15.0))
    th3 = np.exp(np.clip(z[5], -30.0, 5.0))
    return gamma, s2, mean_spread * (1.0 - th1), th1, th2, th3


def _objective(pa: np.ndarray, pb: np.ndarray, mean_b: np.ndarray) -> Callable:
    """Negative log-likelihood of several trial points for the chosen columns."""
    def nll(points: np.ndarray, cols: np.ndarray) -> np.ndarray:
        count = points.shape[0]
        z = points.transpose(1, 0, 2).reshape(points.shape[1], -1)
        j = np.tile(cols, count)
        gamma, s2, th0, th1, th2, th3 = _unpack(z, mean_b[j])
        y = pa[:, j] - gamma * pb[:, j]
        _, total = _kalman(y, s2, th0, th1, th2, th3)
        return total.reshape(count, cols.size)
    return nll


def _nelder_mead(
    nll: Callable, start: np.ndarray, step: np.ndarray, iterations: int,
) -> tuple[np.ndarray, np.ndarray]:
    """Independent Nelder-Mead searches, one per column of ``start``."""
    dim, m = start.shape
    cols = np.arange(m)
    simplex = np.repeat(start[None, :, :], dim + 1, axis=0)
    for i in range(dim):
        simplex[i + 1, i] += step[i]
    f = nll(simplex, cols)
    for _ in range(iterations):
        order = np.argsort(f, axis=0, kind="stable")
        simplex = np.take_along_axis(simplex, order[:, None, :], axis=0)
        f = np.take_along_axis(f, order, axis=0)
        centroid = simplex[:-1].mean(axis=0)
        direction = centroid - simplex[-1]
        # reflection, expansion, outside contraction, inside contraction
        trials = np.stack([centroid + a * direction for a in (1.0, 2.0, 0.5, -0.5)])
        ft = nll(trials, cols)
        fr, fe, fo, fi = ft[0], ft[1], ft[2], ft[3]
        improves = fr < f[0]
        middle = ~improves & (fr < f[-2])
        outside = ~improves & ~middle & (fr < f[-1])
        inside = ~improves & ~middle & ~outside
        choice = np.full(m, -1)
        choice[improves] = np.where(fe[improves] < fr[improves], 1, 0)
        choice[middle] = 0
        choice[outside & (fo <= fr)] = 2
        choice[inside & (fi < f[-1])] = 3
        accept = np.flatnonzero(choice >= 0)
        simplex[-1][:, accept] = trials[choice[accept], :, accept].T
        f[-1, accept] = ft[choice[accept], accept]
        shrink = np.flatnonzero(choice < 0)
        if shrink.size:
            anchor = simplex[0:1, :, shrink]
            shrunk = anchor + 0.5 * (simplex[1:, :, shrink] - anchor)
            simplex[1:, :, shrink] = shrunk
            f[1:, shrink] = nll(shrunk, shrink)
    best = np.argmin(f, axis=0)
    return simplex[best, :, cols].T, f[best, cols]


def _fit(pa: np.ndarray, pb: np.ndarray) -> tuple[np.ndarray, ...]:
    """Maximum-likelihood (gamma, s2, th0, th1, th2, th3) for every column."""
    n = pa.shape[1]
    mean_a = pa.mean(axis=0)
    mean_b = pb.mean(axis=0)
    db = pb - mean_b
    var_b = np.maximum((db * db).mean(axis=0), 1e-12)
    ols = (db * (pa - mean_a)).mean(axis=0) / var_b
    resid = pa - mean_a - ols * db
    var_r = np.maximum((resid * resid).mean(axis=0), 1e-8)
    lag = resid[:-1]
    phi = (resid[1:] * lag).sum(axis=0) / np.maximum((lag * lag).sum(axis=0), 1e-12)
    innov = resid[1:] - phi * lag
    v = np.maximum((innov * innov).mean(axis=0), 1e-8)
    m2 = np.maximum(((pa - ols * pb) ** 2).mean(axis=0), 1e-8)
    a0 = np.arctanh(np.clip(phi, -0.99, 0.99))

    starts = [
        np.stack([ols, mean_a, a0, np.log(share_s * v), np.log(share_2 * v), np.log(th3)])
        for share_s, share_2, th3 in (
            (0.1, 1.0, 0.001 * v / m2),
            (0.5, 0.5, 0.5 * v / m2),
            (0.1, 1.0, np.full(n, 0.05)),
        )
    ]
    step = np.stack([
        0.5 * np.sqrt(var_r / var_b),
        0.5 * np.sqrt(var_r),
        np.full(n, 0.3),
        np.full(n, 1.5),
        np.full(n, 0.7),
        np.full(n, 1.5),
    ])
    count = len(starts)
    multi = _objective(np.tile(pa, (1, count)), np.tile(pb, (1, count)), np.tile(mean_b, count))
    z, f = _nelder_mead(multi, np.concatenate(starts, axis=1), np.tile(step, (1, count)), ITERATIONS)
    pick = np.argmin(f.reshape(count, n), axis=0)
    z = z.reshape(6, count, n)[:, pick, np.arange(n)]

    single = _objective(pa, pb, mean_b)
    for scale in (1.0, 0.3):
        z, _ = _nelder_mead(single, z, scale * step, ITERATIONS)
    return _unpack(z, mean_b)


def _uniforms(count: int) -> np.ndarray:
    """Fixed-seed SplitMix64 uniforms on (0, 1]."""
    x = np.arange(1, count + 1, dtype=np.uint64) * np.uint64(0x9E3779B97F4A7C15)
    x = x + np.uint64(SIM_SEED)
    x = (x ^ (x >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    x = (x ^ (x >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    x = x ^ (x >> np.uint64(31))
    return ((x >> np.uint64(11)).astype(np.float64) + 0.5) / 2.0 ** 53


def _shocks() -> np.ndarray:
    """Standard normal draws (days x paths) by Box-Muller."""
    size = SIM_DAYS * SIM_PATHS
    u = _uniforms(size)
    radius = np.sqrt(-2.0 * np.log(u[: size // 2]))
    angle = 2.0 * math.pi * u[size // 2:]
    draws = np.concatenate([radius * np.cos(angle), radius * np.sin(angle)])
    return draws.reshape(SIM_DAYS, SIM_PATHS)


def _threshold_index(z: np.ndarray) -> np.ndarray:
    """Index of the first threshold >= z (len(THRESHOLDS) if there is none)."""
    return np.clip(np.ceil(z * 10.0) - 1.0, 0, THRESHOLDS.size).astype(np.intp)


def _choose_bands(
    th0: np.ndarray, th1: np.ndarray, th2: np.ndarray, th3: np.ndarray, cost: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Monte Carlo choice of (u, l) for every pair."""
    n = th0.size
    width = THRESHOLDS.size + 1
    size = n * width
    shocks = _shocks()
    a0, a1, a2, a3 = th0[:, None], th1[:, None], th2[:, None], th3[:, None]
    mean = a0 / (1.0 - a1)
    fee_size = cost[:, None]
    base = (np.arange(n) * width)[:, None]
    x = np.repeat(mean, SIM_PATHS, axis=1)

    signs = (1.0, -1.0)  # short side, long side
    peak = [np.zeros_like(x) for _ in signs]
    low = [np.zeros(x.shape, dtype=np.intp) for _ in signs]
    high = [np.zeros(x.shape, dtype=np.intp) for _ in signs]
    diff = [np.zeros(size) for _ in signs]

    for day in range(SIM_DAYS):
        sd = np.sqrt(a2 + a3 * x * x)
        x_new = np.clip(a0 + a1 * x + sd * shocks[day], -1e50, 1e50)
        move = x_new - x
        z = (x_new - mean) / sd
        for side, sign in enumerate(signs):
            s = sign * z
            new_low = _threshold_index(s)
            old_low = (base + low[side]).ravel()
            old_high = (base + high[side]).ravel()
            # Gain over this step of the trades open for thresholds [low, high).
            gain = (-sign * move).ravel()
            diff[side] += np.bincount(old_low, weights=gain, minlength=size)
            diff[side] -= np.bincount(old_high, weights=gain, minlength=size)
            # Cost of entries on the new day, for thresholds [new_low, low).
            fee = np.where((s > 0.0) & (new_low < low[side]), fee_size, 0.0).ravel()
            diff[side] -= np.bincount((base + new_low).ravel(), weights=fee, minlength=size)
            diff[side] += np.bincount(old_low, weights=fee, minlength=size)
            peak[side] = np.where(s > 0.0, np.maximum(peak[side], s), 0.0)
            low[side] = new_low
            high[side] = _threshold_index(peak[side])
        x = x_new

    chosen = []
    for side in range(len(signs)):
        profit = np.cumsum(diff[side].reshape(n, width), axis=1)[:, :-1] / SIM_PATHS
        chosen.append(THRESHOLDS[np.argmax(np.round(profit, 8), axis=1)])
    return chosen[0], -chosen[1]


def _calibrate(pa: np.ndarray, pb: np.ndarray) -> dict[str, np.ndarray]:
    """Parameters and bands from one estimation window (sessions x pairs)."""
    with np.errstate(over="ignore", invalid="ignore", divide="ignore", under="ignore"):
        gamma, s2, th0, th1, th2, th3 = _fit(pa, pb)
        cost = ROUND_TRIP_COST * (pa[-1] + np.abs(gamma) * pb[-1])
        upper, lower = _choose_bands(th0, th1, th2, th3, cost)
    return {
        "gamma": gamma, "s2": s2, "th0": th0, "th1": th1,
        "th2": th2, "th3": th3, "u": upper, "l": lower,
    }


class Strategy(BaseStrategy):
    universe = list(TICKERS)
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        flat = {ticker: 0.0 for ticker in self.universe}
        end = int((prices.index.year < ctx.date.year).sum())
        if end < EST_SESSIONS:
            return flat

        window = prices[TICKERS].iloc[end - EST_SESSIONS:]
        estimation = np.array(window.iloc[:EST_SESSIONS], dtype=float)
        present = np.isfinite(estimation).all(axis=0)
        cols = np.flatnonzero(present[IDX_A] & present[IDX_B])
        if cols.size == 0:
            return flat
        ia, ib = IDX_A[cols], IDX_B[cols]

        key = estimation.tobytes()
        if key not in _CALIBRATIONS:
            _CALIBRATIONS[key] = _calibrate(estimation[:, ia], estimation[:, ib])
        fit = _CALIBRATIONS[key]

        values = np.array(window.ffill(), dtype=float)
        pa, pb = values[:, ia], values[:, ib]
        gamma = fit["gamma"]
        b, _ = _kalman(
            pa - gamma * pb, fit["s2"], fit["th0"], fit["th1"], fit["th2"], fit["th3"]
        )
        mean = fit["th0"] / (1.0 - fit["th1"])
        lagged = np.vstack([b[:1], b[:-1]])
        sd = np.sqrt(fit["th2"] + fit["th3"] * lagged ** 2)
        upper = mean + fit["u"] * sd
        lower = mean + fit["l"] * sd

        # Replay the current year's positions, starting flat.
        position = np.zeros(cols.size)
        wa = np.zeros(cols.size)
        wb = np.zeros(cols.size)
        previous_wa, previous_wb = wa, wb
        for t in range(EST_SESSIONS, len(values)):
            previous_wa, previous_wb = wa, wb
            is_flat = position == 0.0
            short_exit = (position < 0.0) & (
                (b[t] <= mean) | ((b[t - 1] <= upper[t - 1]) & (b[t] > upper[t]))
            )
            long_exit = (position > 0.0) & (
                (b[t] >= mean) | ((b[t - 1] >= lower[t - 1]) & (b[t] < lower[t]))
            )
            short_entry = (
                is_flat & (b[t - 1] > upper[t - 1]) & (mean < b[t]) & (b[t] <= upper[t])
            )
            long_entry = (
                is_flat & (b[t - 1] < lower[t - 1]) & (lower[t] <= b[t]) & (b[t] < mean)
            )
            leaving = short_exit | long_exit
            entering = short_entry | long_entry
            direction = np.where(long_entry, 1.0, -1.0)
            position = np.where(leaving, 0.0, np.where(entering, direction, position))
            gross = pa[t] + np.abs(gamma) * pb[t]
            wa = np.where(
                leaving, 0.0, np.where(entering, direction * SLICE * pa[t] / gross, wa)
            )
            wb = np.where(
                leaving, 0.0,
                np.where(entering, -direction * SLICE * gamma * pb[t] / gross, wb),
            )

        count = len(TICKERS)
        target = (np.bincount(ia, weights=wa, minlength=count)
                  + np.bincount(ib, weights=wb, minlength=count))
        previous = (np.bincount(ia, weights=previous_wa, minlength=count)
                    + np.bincount(ib, weights=previous_wb, minlength=count))

        new_year = len(values) - EST_SESSIONS == 1
        orders: dict[str, float | None] = {}
        for i, ticker in enumerate(TICKERS):
            weight = round(float(target[i]), 12) + 0.0
            changed = weight != round(float(previous[i]), 12) + 0.0
            out_of_line = (weight != 0.0) != (ticker in ctx.holdings)
            orders[ticker] = weight if (new_year or changed or out_of_line) else None
        if all(order is None for order in orders.values()):
            return None
        return orders
