"""Crypto pairs trading with simulated optimal thresholds (BTC/TRX, XRP/DOGE).

Paper: García-Risueño, P., Ortas, E. and Moneva Abadía, J. M. (2025), "The Effect of Fat
Tails on Rules for Optimal Pairs Trading: Performance Implications of Regime Switching with
Poisson Events", International Journal of Financial Studies 13(2), 96. doi:10.3390/ijfs13020096

Rules (meta.json "rules"):
1. Trade two pairs (A against B) separately: BTC-USD/TRX-USD and XRP-USD/DOGE-USD. Use only
   Monday to Friday closes in every fit, signal and exit check; no decision at weekends.
   "Previous day" means the previous weekday.
2. Recalibrate every three months, periods starting 20 Feb, 20 May, 20 Aug and 20 Nov, on the
   weekday closes of the five years before the period start. No pair trades until five full
   years of data exist (first period: 20 November 2022).
3. beta_A, beta_B = OLS slopes (with intercept) of each coin's weekday log return on BTC-USD's.
   gamma = beta_A / beta_B. If beta_B or gamma is not positive, no new trade in that period.
4. s(t) = ln P_A - gamma ln P_B. OLS s(t) = c + phi s(t-1) + e(t), E0 = c / (1 - phi),
   sigma_s = standard deviation of s. If phi is not in (0, 1), no new trade in that period.
5. Fit a Johnson SU distribution to e(t) by maximum likelihood.
6. Simulate 20,000 paths of s(t) = (1 - phi) E0 + phi s(t-1) + e(t), from E0, 522 weekday
   steps, with the same fixed-seed draws for every threshold combination.
7. Stop-loss distance from the spread at entry: 2 sigma_s.
8. Thresholds are chosen separately for the short-spread and long-spread sides. Entry distance
   from E0 in {0.25, 0.5, 0.75, 1, 1.25, 1.5, 2, 2.5} sigma_s, profit distance from the entry
   spread in {0.25, 0.5, 0.75, 1, 1.5, 2, 2.5, 3} sigma_s. Trades follow one another in each
   path, open trades are closed at step 522. Path return = sum of spread gains x 261/522.
   Pick the highest mean / (sqrt(2) x semi-deviation below the mean). If the best mean return
   is not positive, that side does not trade.
9. Flat pair: short the spread if s - E0 >= the short entry distance, long if s - E0 <= minus
   the long entry distance. One trade per pair at a time.
10. k = min(0.5, 1 / (1 + gamma)). Long spread: +k A, -k gamma B. Short: the reverse.
11. Exits at weekday closes against s_in (spread at the entry signal), with gamma and distances
    frozen at entry. Stop: long if s <= s_in - stop, short if s >= s_in + stop. Profit: long if
    s >= s_in + profit, short if s <= s_in - profit.
12. A profit signal is ignored if closing would lose money: long trade result is
    (P_A/P_A_entry - 1) - gamma (P_B/P_B_entry - 1), short is the negative.
13. Close any trade still open once 522 weekdays have passed since entry.
14. A new calibration applies only to new entries. A closed pair may reopen from the next
    weekday. At weekends, and on weekdays with no opening or closing, make no change; otherwise
    set the target weights of all open trades and zero for the rest.

Implementation notes
* Stops and profit targets are checked on daily closes only (close-based).
* An open trade's calibration is rebuilt from its signal date, which is the last weekday before
  ctx.entry_date (the fill). The same past data gives the same gamma, s_in and distances.
* Random draws: a counter-based SplitMix64 generator with a fixed seed, then Box-Muller.
* The long side is the short side run on the mirrored paths (E0 - s).
* The threshold search is expensive, so its result is memoised. The key holds every input of the
  search (phi, sigma_s and the residuals), so the memo never changes a result.
* Standard deviation of s uses ddof=1. A trade result of exactly zero counts as not losing.
* expanding = True: the five-year windows of older, still open trades stay available.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "BTC-USD"
PAIRS = (("BTC-USD", "TRX-USD"), ("XRP-USD", "DOGE-USD"))
PERIOD_MONTHS = (2, 5, 8, 11)
PERIOD_DAY = 20
WINDOW_YEARS = 5
ENTRY_GRID = (0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 2.5)
PROFIT_GRID = (0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 2.5, 3.0)
STOP_SIGMAS = 2.0
N_PATHS = 20_000
N_STEPS = 522
CHUNK = 2_000
WEEKDAYS_PER_YEAR = 261
MAX_HOLD = 522
MAX_K = 0.5
SEED = 20250220
SHORT = -1
LONG = 1

# Pure memo of the threshold search: {all its inputs: its result}.
_MEMO: dict[tuple, dict[int, tuple[float, float] | None]] = {}


@dataclass(frozen=True)
class Fit:
    gamma: float
    phi: float
    e0: float
    sigma: float
    resid: np.ndarray


def _period_start(date: pd.Timestamp) -> pd.Timestamp:
    starts = [pd.Timestamp(year=y, month=m, day=PERIOD_DAY)
              for y in (date.year - 1, date.year) for m in PERIOD_MONTHS]
    return max(s for s in starts if s <= date)


def _slope(y: np.ndarray, x: np.ndarray) -> float:
    dx = x - x.mean()
    return float(np.dot(dx, y - y.mean()) / np.dot(dx, dx))


def _fit_period(weekdays: pd.DataFrame, a: str, b: str, start: pd.Timestamp) -> Fit | None:
    first = start - pd.DateOffset(years=WINDOW_YEARS)
    if weekdays.index[0] > first:
        return None
    window = weekdays.loc[(weekdays.index >= first) & (weekdays.index < start)]
    log_a = np.log(window[a].to_numpy(dtype=float))
    log_b = np.log(window[b].to_numpy(dtype=float))
    market = np.diff(np.log(window[MARKET].to_numpy(dtype=float)))
    beta_a = _slope(np.diff(log_a), market)
    beta_b = _slope(np.diff(log_b), market)
    if not beta_b > 0.0:
        return None
    gamma = beta_a / beta_b
    if not gamma > 0.0:
        return None
    spread = log_a - gamma * log_b
    lag, lead = spread[:-1], spread[1:]
    phi = _slope(lead, lag)
    if not 0.0 < phi < 1.0:
        return None
    c = float(lead.mean() - phi * lag.mean())
    resid = lead - c - phi * lag
    return Fit(gamma, phi, c / (1.0 - phi), float(spread.std(ddof=1)), resid)


def _nelder_mead(f, x0: np.ndarray) -> tuple[np.ndarray, float]:
    points = np.vstack([x0, x0 + 0.25 * np.eye(len(x0))])
    values = np.array([f(p) for p in points])
    for _ in range(2000):
        order = np.argsort(values, kind="stable")
        points, values = points[order], values[order]
        if values[-1] - values[0] < 1e-10 and np.abs(points[1:] - points[0]).max() < 1e-6:
            break
        centre = points[:-1].mean(axis=0)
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
            other = reflected if f_reflected < values[-1] else points[-1]
            contracted = centre + 0.5 * (other - centre)
            f_contracted = f(contracted)
            if f_contracted < min(f_reflected, values[-1]):
                points[-1], values[-1] = contracted, f_contracted
            else:
                points[1:] = points[0] + 0.5 * (points[1:] - points[0])
                values[1:] = [f(p) for p in points[1:]]
    best = int(np.argmin(values))
    return points[best].copy(), float(values[best])


def _fit_johnson_su(resid: np.ndarray) -> tuple[float, float, float, float]:
    """Maximum likelihood (loc, scale, a, b), fitted on standardised residuals."""
    centre = float(np.median(resid))
    spread = float(np.std(resid))
    z = (resid - centre) / spread

    def nll(p: np.ndarray) -> float:
        loc, log_scale, a, log_b = (float(v) for v in p)
        if abs(log_scale) > 10.0 or abs(log_b) > 10.0:
            return math.inf
        y = (z - loc) * math.exp(-log_scale)
        u = a + math.exp(log_b) * np.arcsinh(y)
        return float(np.mean(0.5 * u * u + 0.5 * np.log1p(y * y))) + log_scale - log_b

    starts = ((0.0, 0.0, 0.0, 0.0), (0.0, math.log(0.5), 0.0, 0.0),
              (0.0, math.log(2.0), 0.0, math.log(2.0)), (0.0, 0.0, 0.0, math.log(1.5)))
    fits = [_nelder_mead(nll, np.array(s)) for s in starts]
    best = min(fits, key=lambda fit: fit[1])
    p, _ = _nelder_mead(nll, best[0])
    return centre + spread * float(p[0]), spread * math.exp(p[1]), float(p[2]), math.exp(p[3])


def _uniforms(counter: np.ndarray) -> np.ndarray:
    """SplitMix64 output for each counter, as floats in [0, 1)."""
    z = (counter + np.uint64(1)) * np.uint64(0x9E3779B97F4A7C15) + np.uint64(SEED)
    z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    z = z ^ (z >> np.uint64(31))
    return (z >> np.uint64(11)).astype(np.float64) * 2.0 ** -53


def _normals(first_path: int) -> np.ndarray:
    """Fixed standard normal draws (steps, CHUNK paths) by Box-Muller."""
    paths = np.arange(first_path, first_path + CHUNK, dtype=np.uint64)
    steps = np.arange(N_STEPS, dtype=np.uint64)
    index = paths[None, :] * np.uint64(N_STEPS) + steps[:, None]
    u1 = _uniforms(index * np.uint64(2))
    u2 = _uniforms(index * np.uint64(2) + np.uint64(1))
    return np.sqrt(-2.0 * np.log1p(-u1)) * np.cos(2.0 * math.pi * u2)


def _simulate(x: np.ndarray, entry: np.ndarray, profit: np.ndarray, stop: np.float32) -> np.ndarray:
    """Short-side spread gains (combinations, paths) on paths x = s - E0 (steps, paths).

    A flat cell has bounds (-inf, entry); an open one (x_in - profit, x_in + stop).
    Only cells whose bound is reached at a step are updated.
    """
    n_paths = x.shape[1]
    up = np.repeat(entry[:, None], n_paths, axis=1)
    low = np.full(up.shape, -np.inf, dtype=np.float32)
    gain = np.zeros(up.shape, dtype=np.float32)
    up_flat, low_flat, gain_flat = up.ravel(), low.ravel(), gain.ravel()  # views
    for xt in x:
        hit = np.flatnonzero((xt >= up) | (xt <= low))
        combo, path = np.divmod(hit, n_paths)
        value = xt[path]
        held = low_flat[hit] > -np.inf
        closed = hit[held]
        gain_flat[closed] += up_flat[closed] - stop - value[held]
        up_flat[closed] = entry[combo[held]]
        low_flat[closed] = -np.inf
        flat = ~held
        opened = hit[flat]
        up_flat[opened] = value[flat] + stop
        low_flat[opened] = value[flat] - profit[combo[flat]]
    gain += np.where(low > -np.inf, up - stop - x[-1], np.float32(0.0))
    return gain


def _optimise(fit: Fit) -> dict[int, tuple[float, float] | None]:
    """(entry distance, profit distance) in spread units for each side, or None."""
    loc, scale, a, b = _fit_johnson_su(fit.resid)
    entry = np.repeat(np.array(ENTRY_GRID), len(PROFIT_GRID)) * fit.sigma
    profit = np.tile(np.array(PROFIT_GRID), len(ENTRY_GRID)) * fit.sigma
    entry32, profit32 = entry.astype(np.float32), profit.astype(np.float32)
    stop = np.float32(STOP_SIGMAS * fit.sigma)

    gains: dict[int, list[np.ndarray]] = {SHORT: [], LONG: []}
    for first_path in range(0, N_PATHS, CHUNK):
        shocks = loc + scale * np.sinh((_normals(first_path) - a) / b)
        x = np.empty(shocks.shape, dtype=np.float32)
        level = np.zeros(CHUNK)
        for step in range(N_STEPS):
            level = fit.phi * level + shocks[step]
            x[step] = level
        gains[SHORT].append(_simulate(x, entry32, profit32, stop))
        gains[LONG].append(_simulate(-x, entry32, profit32, stop))

    chosen: dict[int, tuple[float, float] | None] = {}
    for side, parts in gains.items():
        returns = np.concatenate(parts, axis=1).astype(np.float64) * (WEEKDAYS_PER_YEAR / N_STEPS)
        mean = returns.mean(axis=1)
        shortfall = np.minimum(returns - mean[:, None], 0.0)
        semi = np.sqrt((shortfall ** 2).mean(axis=1))
        ratio = np.full(mean.shape, -np.inf)
        valid = semi > 0.0
        ratio[valid] = mean[valid] / (math.sqrt(2.0) * semi[valid])
        best = int(np.argmax(ratio))
        if valid[best] and mean[best] > 0.0:
            chosen[side] = (float(entry[best]), float(profit[best]))
        else:
            chosen[side] = None
    return chosen


def _thresholds(fit: Fit) -> dict[int, tuple[float, float] | None]:
    key = (fit.phi, fit.sigma, tuple(fit.resid.tolist()))
    if key not in _MEMO:
        _MEMO[key] = _optimise(fit)
    return _MEMO[key]


def _spread(weekdays: pd.DataFrame, a: str, b: str, gamma: float, date: pd.Timestamp) -> float:
    return math.log(weekdays.at[date, a]) - gamma * math.log(weekdays.at[date, b])


def _entry_signal(weekdays: pd.DataFrame, a: str, b: str) -> tuple[int, float] | None:
    """(side, gamma) if a flat pair opens a trade at the latest close, else None."""
    date = weekdays.index[-1]
    fit = _fit_period(weekdays, a, b, _period_start(date))
    if fit is None:
        return None
    deviation = _spread(weekdays, a, b, fit.gamma, date) - fit.e0
    side = SHORT if deviation > 0.0 else LONG
    level = _thresholds(fit)[side]
    if level is None or abs(deviation) < level[0]:
        return None
    return side, fit.gamma


def _kept_gamma(weekdays: pd.DataFrame, a: str, b: str, side: int, ctx: Context) -> float | None:
    """The frozen gamma if the open trade is kept, None if it must be closed."""
    date = weekdays.index[-1]
    entered = ctx.entry_date[a]
    signal = weekdays.index[weekdays.index < entered][-1]
    fit = _fit_period(weekdays, a, b, _period_start(signal))
    if fit is None:
        return None
    # Spread move since the signal, positive when in the trade's favour.
    move = side * (_spread(weekdays, a, b, fit.gamma, date) - _spread(weekdays, a, b, fit.gamma, signal))
    if move <= -STOP_SIGMAS * fit.sigma:
        return None
    if int(np.busday_count(entered.date(), date.date())) >= MAX_HOLD:
        return None
    result = side * ((weekdays.at[date, a] / ctx.entry_price[a] - 1.0)
                     - fit.gamma * (weekdays.at[date, b] / ctx.entry_price[b] - 1.0))
    if result >= 0.0 and move >= PROFIT_GRID[0] * fit.sigma:
        level = _thresholds(fit)[side]
        if level is not None and move >= level[1]:
            return None
    return fit.gamma


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "TRX-USD", "XRP-USD", "DOGE-USD"]
    rebalance = "D"
    lookback = 1827  # five years of calendar days
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if ctx.date.day_of_week >= 5 or prices.iloc[-1].isna().any():
            return None
        weekdays = prices[prices.index.day_of_week < 5].dropna()

        targets = dict.fromkeys(self.universe, 0.0)
        changed = False
        for a, b in PAIRS:
            if a in ctx.holdings and b in ctx.holdings:
                side = LONG if ctx.holdings[a] > 0.0 else SHORT
                gamma = _kept_gamma(weekdays, a, b, side, ctx)
                if gamma is None:
                    changed = True
                    continue
            else:
                opening = _entry_signal(weekdays, a, b)
                if opening is None:
                    continue
                side, gamma = opening
                changed = True
            k = min(MAX_K, 1.0 / (1.0 + gamma))
            targets[a] = float(side * k)
            targets[b] = float(-side * k * gamma)

        return targets if changed else None
