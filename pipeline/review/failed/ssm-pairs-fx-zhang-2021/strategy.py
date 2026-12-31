"""State-space pairs trading on related G10 currencies.

Paper: Zhang, G. (2021), "Pairs trading with general state space models",
Quantitative Finance. doi:10.1080/14697688.2021.1890806 (arXiv:2005.09794)

Rules (meta.json "rules"):
1. Trade three spreads independently, written as (A, B): (AUD_USD, NZD_USD),
   (USD_NOK, USD_SEK) and (EUR_USD, GBP_USD). Use daily price levels, not logs.
   The choice of these currency pairs is ours; the paper trades stocks and ETFs.
2. For each spread use the model A_t = gamma*B_t + x_t + eps_t, with eps_t
   normal(0, s2), and x_{t+1} = th0 + th1*x_t + sqrt(th2 + th3*x_t^2)*eta, with
   eta standard normal. There is no separate intercept in the price equation.
3. Filter x with a Kalman filter. From the previous filtered mean b and variance
   P: predicted mean c = th0 + th1*b; predicted variance
   Q = th1^2*P + th2 + th3*(b^2 + P); V = Q + s2; K = Q/V;
   new b = c + K*(A_t - gamma*B_t - c); new P = Q - K^2*V. The filtered spread
   z_t is the new b. Start with b = A - gamma*B on the first day of the window,
   and P = the sample variance of the OLS residuals of A on B (our choice).
4. Parameters (gamma, th0, th1, th2, th3, s2) are maximum-likelihood estimates:
   maximise the sum of the Gaussian log densities of A_t around gamma*B_t + c
   with variance V. Estimate them once per calendar year on the 430 sessions
   ending at the last session of the previous year, and keep them fixed during
   the year (window and yearly refit are our choice).
5. The mean of the spread, used as the exit level, is C = th0/(1 - th1).
6. Bands change with volatility: g_t = sqrt(th2 + th3*z_{t-1}^2), upper band
   U_t = C + u*g_t and lower band L_t = C + l*g_t, with u > 0 and l < 0. Using
   the conditional one-step standard deviation as the band unit is our reading.
7. At each yearly estimation, choose u and l by Monte Carlo on the fitted spread
   equation: 2,000 paths (our choice; the paper uses 10,000) of 1,000 days, each
   starting at C, with a fixed random seed. Apply the same entry and exit rules
   to the simulated x, with bands computed from the previous simulated x. A
   trade's gain is its change in x in the favourable direction, less a cost of
   0.002*(A + |gamma|*B) per completed trade, using A and B on the last day of
   the estimation window (the paper's 20 bp per leg, converted to spread units
   by us).
8. Search u over 0.1, 0.2, ..., 2.5 and l over -0.1, -0.2, ..., -2.5. Pick the
   values with the highest average cumulative gain over the paths (maximising
   cumulative return rather than Sharpe ratio is our choice). Upper-side and
   lower-side trades do not overlap, so u and l can be optimised separately.
9. Entry when flat: go short the spread when z_{t-1} >= U_{t-1}, z_t < U_t and
   z_t > C (the spread crosses the upper band from above). Go long the spread
   when z_{t-1} <= L_{t-1}, z_t > L_t and z_t < C (it crosses the lower band
   from below).
10. Exit: close a short spread when z_t <= C (mean reached) or z_t >= U_t (back
    above the upper band). Close a long spread when z_t >= C or z_t <= L_t. No
    new entry on the day of an exit (our choice).
11. A short spread means selling 1 unit of A and buying gamma units of B; a long
    spread is the reverse. In weights, for a long spread
    w_A = +A/(A + |gamma|*B) and w_B = -gamma*B/(A + |gamma|*B), times the slice
    size, using prices and gamma at entry. Reverse both signs for a short spread.
12. Each of the three spreads has a slice of one third of NAV in gross exposure
    when open and zero when flat, so total gross exposure is at most 1. Signals
    are checked daily; weights are changed only when some spread opens, closes
    or changes direction (our choice).

Implementation notes
* No state is kept between calls, so each call refits the current year's
  parameters and bands from the same 430 rows. The result depends only on the
  data passed in.
* The filter and the entry/exit rules are replayed from flat, from the first row
  of the estimation window through the decision date. Signals start on the third
  row, the first with both bands defined.
* The likelihood starts on the second row (the first initialises the filter).
* Maximum likelihood uses Nelder-Mead with one restart, on transformed
  parameters (0 < th1 < 0.999, th2 > 0, 0 <= th3 < 0.99, s2 > 0). The level
  th0/(1 - th1) is searched relative to the mean of B to improve conditioning.
* Random draws come from a fixed-seed SplitMix64 sequence with Box-Muller.
* Simulated x is clipped to C +/- 50*sqrt(th2) to stop divergence.
* Band search: with s = (x - C)/g, a short trade with band u is open while
  0 < s < u and s has been >= u since it was last <= 0. This gives the gains and
  trade counts for all band values at once. A trade still open at the end of a
  path is marked at the last x and charged the cost. Ties take the wider band.
* A spread's held direction is the sign of the A leg. When any direction
  changes, the full weight vector is sent, so other open spreads are reset to
  their entry weights.
* A row with a missing price is skipped, which keeps the previous state.
* lookback = 700 covers the 430 estimation rows plus one year of weekdays.
"""
from __future__ import annotations

import math
from typing import Callable

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SPREADS = (("AUD_USD", "NZD_USD"), ("USD_NOK", "USD_SEK"), ("EUR_USD", "GBP_USD"))
SLICE = 1.0 / 3.0
EST_ROWS = 430
N_PATHS = 2000
N_DAYS = 1000
SEED = 12345
COST_RATE = 0.002
CLIP_SD = 50.0
GRID = np.arange(1, 26) / 10.0
TH1_MAX = 0.999
TH3_MAX = 0.99
MAX_ITER = 1000


def _normals() -> np.ndarray:
    """Fixed standard normal draws, shape (N_DAYS, N_PATHS)."""
    size = N_DAYS * N_PATHS
    counter = np.arange(1, size + 1, dtype=np.uint64)
    bits = counter * np.uint64(0x9E3779B97F4A7C15) + np.uint64(SEED)
    bits = (bits ^ (bits >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    bits = (bits ^ (bits >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    bits = bits ^ (bits >> np.uint64(31))
    uniform = ((bits >> np.uint64(11)).astype(np.float64) + 0.5) * 2.0 ** -53
    half = size // 2
    radius = np.sqrt(-2.0 * np.log(uniform[:half]))
    angle = 2.0 * math.pi * uniform[half:]
    draws = np.concatenate([radius * np.cos(angle), radius * np.sin(angle)])
    return draws.reshape(N_DAYS, N_PATHS)


DRAWS = _normals()


def _logistic(value: float) -> float:
    return 1.0 / (1.0 + math.exp(-min(max(value, -30.0), 30.0)))


def _safe_exp(value: float) -> float:
    return math.exp(min(max(value, -50.0), 20.0))


def _nelder_mead(
    func: Callable[[np.ndarray], float], start: np.ndarray, steps: np.ndarray
) -> np.ndarray:
    points = np.vstack([start, start + np.diag(steps)])
    values = np.array([func(p) for p in points])
    for _ in range(MAX_ITER):
        order = np.argsort(values, kind="stable")
        points, values = points[order], values[order]
        if values[-1] - values[0] < 1e-7 and np.abs(points[1:] - points[0]).max() < 1e-4:
            break
        centroid = points[:-1].mean(axis=0)
        reflected = 2.0 * centroid - points[-1]
        f_reflected = func(reflected)
        if f_reflected < values[0]:
            expanded = 3.0 * centroid - 2.0 * points[-1]
            f_expanded = func(expanded)
            if f_expanded < f_reflected:
                points[-1], values[-1] = expanded, f_expanded
            else:
                points[-1], values[-1] = reflected, f_reflected
        elif f_reflected < values[-2]:
            points[-1], values[-1] = reflected, f_reflected
        else:
            towards = reflected if f_reflected < values[-1] else points[-1]
            contracted = 0.5 * (centroid + towards)
            f_contracted = func(contracted)
            if f_contracted < min(f_reflected, values[-1]):
                points[-1], values[-1] = contracted, f_contracted
            else:
                points[1:] = points[0] + 0.5 * (points[1:] - points[0])
                values[1:] = [func(p) for p in points[1:]]
    return points[int(np.argmin(values))]


def _fit(a: np.ndarray, b: np.ndarray) -> tuple[list[float], float] | None:
    """MLE of (gamma, th0, th1, th2, th3, s2) and the initial filter variance."""
    mean_a, mean_b = float(a.mean()), float(b.mean())
    spread_b = float(((b - mean_b) ** 2).sum())
    if spread_b <= 0.0:
        return None
    slope = float(((b - mean_b) * (a - mean_a)).sum()) / spread_b
    intercept = mean_a - slope * mean_b
    resid = a - intercept - slope * b
    p0 = float(np.var(resid, ddof=1))
    diff_var = float(np.var(np.diff(resid), ddof=1))
    if p0 <= 0.0 or diff_var <= 0.0:
        return None
    a_list, b_list = a.tolist(), b.tolist()

    def unpack(raw: np.ndarray) -> list[float]:
        gamma, level, r1, r2, r3, r4 = raw.tolist()
        th1 = TH1_MAX * _logistic(r1)
        centre = level - (gamma - slope) * mean_b
        return [gamma, centre * (1.0 - th1), th1, _safe_exp(r2),
                TH3_MAX * _logistic(r3), _safe_exp(r4)]

    def negative_loglik(raw: np.ndarray) -> float:
        gamma, th0, th1, th2, th3, s2 = unpack(raw)
        mean = a_list[0] - gamma * b_list[0]
        var = p0
        total = 0.0
        for price_a, price_b in zip(a_list[1:], b_list[1:]):
            pred = th0 + th1 * mean
            pred_var = th1 * th1 * var + th2 + th3 * (mean * mean + var)
            total_var = pred_var + s2
            error = price_a - gamma * price_b - pred
            total += math.log(total_var) + error * error / total_var
            gain = pred_var / total_var
            mean = pred + gain * error
            var = pred_var - gain * gain * total_var
        return 0.5 * total if math.isfinite(total) else math.inf

    start = np.array([
        slope,
        intercept,
        math.log((0.95 / TH1_MAX) / (1.0 - 0.95 / TH1_MAX)),
        math.log(diff_var),
        math.log((0.05 / TH3_MAX) / (1.0 - 0.05 / TH3_MAX)),
        math.log(0.1 * diff_var),
    ])
    steps = np.array([0.05 * max(abs(slope), 0.1), 0.5 * math.sqrt(p0), 1.0, 0.5, 1.0, 1.0])
    first = _nelder_mead(negative_loglik, start, steps)
    best = _nelder_mead(negative_loglik, first, steps)
    return unpack(best), p0


def _best_band(score: np.ndarray, y: np.ndarray, cost: float) -> float:
    """Band width in GRID with the highest net gain for trades that fade ``score``.

    ``score`` and ``y`` have shape (days, paths). A trade is entered when the
    score crosses the band from above while still positive, gains the fall in
    ``y``, and ends when the score is <= 0 or back at or above the band.
    """
    n = len(GRID)
    level = np.searchsorted(GRID, score, side="right")  # band values <= score
    offset = np.cumsum(score <= 0.0, axis=0) * (n + 1)
    highest = np.maximum.accumulate(level + offset, axis=0) - offset
    change = (y[:-1] - y[1:]).ravel()
    held = np.bincount(highest[:-1].ravel(), weights=change, minlength=n + 1)
    held = held - np.bincount(level[:-1].ravel(), weights=change, minlength=n + 1)
    gain = np.cumsum(held[::-1])[::-1][1:]
    entry = (score[1:] > 0.0) & (level[1:] < level[:-1])
    crossed = np.bincount(level[:-1][entry], minlength=n + 1)
    crossed = crossed - np.bincount(level[1:][entry], minlength=n + 1)
    trades = np.cumsum(crossed[::-1])[::-1][1:]
    net = np.round(np.where(trades > 0, gain - cost * trades, 0.0) / N_PATHS, 9)
    return float(GRID[n - 1 - int(np.argmax(net[::-1]))])


def _bands(params: list[float], cost: float) -> tuple[float, float]:
    """(u, l) chosen by Monte Carlo on the fitted spread equation."""
    _, th0, th1, th2, th3, _ = params
    centre = th0 / (1.0 - th1)
    limit = CLIP_SD * math.sqrt(th2)
    x = np.empty((N_DAYS + 1, N_PATHS))
    x[0] = centre
    for t in range(N_DAYS):
        prev = x[t]
        step = th0 + th1 * prev + np.sqrt(th2 + th3 * prev * prev) * DRAWS[t]
        x[t + 1] = np.clip(step, centre - limit, centre + limit)
    score = np.zeros_like(x)
    score[1:] = (x[1:] - centre) / np.sqrt(th2 + th3 * x[:-1] ** 2)
    upper = _best_band(score, x, cost)
    lower = -_best_band(-score, -x, cost)
    return upper, lower


def _filter(a: list[float], b: list[float], params: list[float], p0: float) -> list[float]:
    gamma, th0, th1, th2, th3, s2 = params
    mean = a[0] - gamma * b[0]
    var = p0
    path = [mean]
    for price_a, price_b in zip(a[1:], b[1:]):
        pred = th0 + th1 * mean
        pred_var = th1 * th1 * var + th2 + th3 * (mean * mean + var)
        total_var = pred_var + s2
        gain = pred_var / total_var
        mean = pred + gain * (price_a - gamma * price_b - pred)
        var = pred_var - gain * gain * total_var
        path.append(mean)
    return path


def _replay(z: list[float], params: list[float], upper: float, lower: float) -> tuple[int, int]:
    """(state, entry row) after applying the entry and exit rules from flat."""
    _, th0, th1, th2, th3, _ = params
    centre = th0 / (1.0 - th1)
    state, entry = 0, 0
    for t in range(2, len(z)):
        width = math.sqrt(th2 + th3 * z[t - 1] ** 2)
        prev_width = math.sqrt(th2 + th3 * z[t - 2] ** 2)
        high, low = centre + upper * width, centre + lower * width
        if state == -1:
            if z[t] <= centre or z[t] >= high:
                state = 0
        elif state == 1:
            if z[t] >= centre or z[t] <= low:
                state = 0
        elif z[t - 1] >= centre + upper * prev_width and centre < z[t] < high:
            state, entry = -1, t
        elif z[t - 1] <= centre + lower * prev_width and low < z[t] < centre:
            state, entry = 1, t
    return state, entry


def _spread_target(pair: pd.DataFrame, year: int) -> tuple[int, float, float]:
    """(state, weight of A, weight of B) for one spread at the last row of ``pair``."""
    flat = (0, 0.0, 0.0)
    before = pair.loc[pair.index.year < year].iloc[-EST_ROWS:]
    if len(before) < EST_ROWS:
        return flat
    estimation = before.dropna()
    if len(estimation) < 3:
        return flat
    est_a = estimation.iloc[:, 0].to_numpy(dtype=float)
    est_b = estimation.iloc[:, 1].to_numpy(dtype=float)
    fitted = _fit(est_a, est_b)
    if fitted is None:
        return flat
    params, p0 = fitted
    gamma = params[0]
    cost = COST_RATE * (float(est_a[-1]) + abs(gamma) * float(est_b[-1]))
    upper, lower = _bands(params, cost)

    window = pair.loc[before.index[0]:].dropna()
    a = window.iloc[:, 0].tolist()
    b = window.iloc[:, 1].tolist()
    state, entry = _replay(_filter(a, b, params, p0), params, upper, lower)
    if state == 0:
        return flat
    gross = a[entry] + abs(gamma) * b[entry]
    weight_a = state * SLICE * a[entry] / gross
    weight_b = -state * SLICE * gamma * b[entry] / gross
    return state, float(weight_a), float(weight_b)


class Strategy(BaseStrategy):
    universe = ["AUD_USD", "NZD_USD", "USD_NOK", "USD_SEK", "EUR_USD", "GBP_USD"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target: dict[str, float] = {}
        changed = False
        for leg_a, leg_b in SPREADS:
            state, weight_a, weight_b = _spread_target(prices[[leg_a, leg_b]], ctx.date.year)
            held = ctx.holdings.get(leg_a, 0.0)
            held_state = int(held > 0.0) - int(held < 0.0)
            changed = changed or state != held_state
            target[leg_a] = weight_a
            target[leg_b] = weight_b
        return target if changed else None
