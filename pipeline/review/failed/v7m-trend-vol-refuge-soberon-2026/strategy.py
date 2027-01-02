"""Country ETF volatility target and trend filter with a monthly Treasury refuge (v7m).

Paper: Soberon, G. (2026), "Protecting an S&P 500 Investment in the Currency You Spend:
Out-of-Sample Tests of Volatility, Trend and Local-Rate Rules across 31 Currencies",
Zenodo (working paper). doi:10.5281/zenodo.25406056

Rules (meta.json "rules"):
1. The universe is 15 country ETFs: EWK, EWO, EPOL, THD, EIDO, EPHE, ENZL, EIRL, EDEN,
   EFNL, GREK, EPU, ARGT, VNM and NORW. Each is run as a separate sleeve (its own
   account) with its own equity target, equity holding and refuge holding. All sleeves
   start with 1/15 of NAV (equal starting capital is our choice), and money is never
   moved from one sleeve to another.
2. The review takes place on the first NYSE session of each month, using closes up to
   and including that day. On all other days the function returns no change.
3. For each ETF, fit a GARCH(1,1) with a constant mean and normal innovations by maximum
   likelihood to its last 1,000 daily simple returns in percent. Sum the 21 daily
   variance forecasts and set annualised volatility sigma = sqrt(sum) / 100 *
   sqrt(252/21). If the fit fails or does not converge, use the sample standard deviation
   of the same 1,000 returns times sqrt(252).
4. The sleeve's candidate equity exposure is 0.15 / sigma, limited to the range 0.30 to
   1.00.
5. If the ETF's close on the review day is below its 210-day simple moving average (the
   last 210 closes, including that day), the candidate exposure is 0.30 whatever the
   volatility forecast.
6. The candidate replaces the sleeve's current target exposure only if the two differ by
   at least 0.20 in absolute terms; otherwise the previous target is kept. The comparison
   is with the previous target, not with the drifted equity weight. Before the first
   review the target is 1.00.
7. The bond signal is read only at the monthly review. If IEF's close is above its own
   210-day simple moving average, the refuge is IEF until the next review; otherwise it
   is BIL (T-bills).
8. Holdings drift with their own returns between trades. The first review sets each
   sleeve to its target in its ETF and the rest in the refuge. At a later review, a
   sleeve whose target has changed is reset, within its own current value, to the new
   target in the ETF and one minus that target in the refuge. A sleeve whose target has
   not changed keeps its drifted ETF and refuge holdings, except that when the bond
   signal has changed its whole refuge holding moves from IEF to BIL or back, leaving the
   ETF holding as it is.
9. If no sleeve target and no bond signal changed at a review, return no change.
   Otherwise return portfolio weights equal to the desired value of each holding divided
   by total NAV, using drifted values computed from closing prices for every holding that
   is not being traded (IEF or BIL is the sum across sleeves). The portfolio is long only
   with no leverage. Orders are decided at the close and filled at the next session's
   close.

Implementation notes
* No state is kept between calls. On each review day every earlier review is replayed
  from the first one at which the ETFs have 1,000 returns (the history is expanding).
  That first review is the strategy's first trade; until then it holds nothing.
* Replay: a trade decided at close T fills at close T+1, where units = decided weight *
  NAV(T+1) / price(T+1), each sleeve keeping its own share of the refuge weight. Trading
  costs are ignored in the replay.
* If a review changes nothing but the account holds nothing, the replayed drifted
  weights are returned so that the account is invested.
* Missing closes are carried forward.
* GARCH follows the arch package defaults: variance initialised with an exponentially
  weighted backcast (decay 0.94) of the first 75 squared demeaned returns, omega > 0,
  alpha >= 0, beta >= 0, alpha + beta < 1. It is fitted on returns scaled to unit
  variance by damped Fisher scoring from the best of a fixed grid of starting values.
  Many series are fitted side by side, each with its own steps and convergence test.
* A sleeve below its moving average needs no volatility fit (rule 5), so none is run.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ETFS = ["EWK", "EWO", "EPOL", "THD", "EIDO", "EPHE", "ENZL", "EIRL",
        "EDEN", "EFNL", "GREK", "EPU", "ARGT", "VNM", "NORW"]
BOND = "IEF"
BILLS = "BIL"

RETURNS = 1000
HORIZON = 21
TARGET_VOL = 0.15
MIN_EXPOSURE = 0.30
MAX_EXPOSURE = 1.00
SMA_DAYS = 210
BAND = 0.20
BAND_TOL = 1e-12
START_TARGET = 1.00

BACKCAST_DAYS = 75
BACKCAST_DECAY = 0.94
START_ALPHA = (0.01, 0.05, 0.10, 0.20)
START_PERSISTENCE = (0.50, 0.70, 0.90, 0.98)
# Parameters: mean, omega, persistence (alpha + beta), alpha's share of the persistence.
LOWER = (-10.0, 1e-8, 0.0, 0.0)
UPPER = (10.0, 10.0, 0.999999, 1.0)
MAX_ITER = 200
GRAD_TOL = 1e-4
STALL_GRAD_TOL = 1.0
LIKELIHOOD_TOL = 1e-7
CHUNK = 120


def _recurse(y: np.ndarray, beta: np.ndarray) -> np.ndarray:
    """Solve y[t] = source[t] + beta * y[t-1] in place, doubling the reach each pass."""
    step = 1
    while step < len(y):
        factor = beta ** step
        factor = np.where(factor > 1e-200, factor, 0.0)
        y[step:] += factor * y[:-step]
        step *= 2
    return y


def _variances(x: np.ndarray, backcast: np.ndarray,
               theta: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Residuals, lagged squared residuals and conditional variances (days x series)."""
    mean, omega, persistence, share = theta.T
    alpha = persistence * share
    beta = persistence * (1.0 - share)
    resid = x - mean
    lag_sq = np.empty_like(resid)
    lag_sq[0] = backcast
    lag_sq[1:] = resid[:-1] ** 2
    source = omega + alpha * lag_sq
    source[0] += beta * backcast
    return resid, lag_sq, _recurse(source, beta)


def _loss(resid: np.ndarray, variance: np.ndarray) -> np.ndarray:
    """Negative Gaussian log likelihood of each series, without the constant."""
    return 0.5 * (np.log(variance) + resid ** 2 / variance).sum(axis=0)


def _derivatives(x: np.ndarray, backcast: np.ndarray,
                 theta: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Loss, gradient and Fisher information of each series."""
    _, _, persistence, share = theta.T
    alpha = persistence * share
    beta = persistence * (1.0 - share)
    resid, lag_sq, variance = _variances(x, backcast, theta)

    source = np.empty((x.shape[0], 4, x.shape[1]))
    source[0, 0] = 0.0
    source[1:, 0] = -2.0 * alpha * resid[:-1]
    source[:, 1] = 1.0
    source[:, 2] = lag_sq
    source[0, 3] = backcast
    source[1:, 3] = variance[:-1]
    raw = _recurse(source, beta)  # by mean, omega, alpha, beta

    slope = np.empty_like(raw)
    slope[:, 0] = raw[:, 0]
    slope[:, 1] = raw[:, 1]
    slope[:, 2] = share * raw[:, 2] + (1.0 - share) * raw[:, 3]
    slope[:, 3] = persistence * (raw[:, 2] - raw[:, 3])

    score = 0.5 * (1.0 - resid ** 2 / variance) / variance
    grad = np.einsum("tk,tik->ki", score, slope)
    grad[:, 0] -= (resid / variance).sum(axis=0)
    scaled = slope / variance[:, None, :]
    info = 0.5 * np.einsum("tik,tjk->kij", scaled, scaled)
    info[:, 0, 0] += (1.0 / variance).sum(axis=0)
    return _loss(resid, variance), grad, info


def _fit(x: np.ndarray, backcast: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Maximum likelihood GARCH(1,1) per column: parameters and a converged flag."""
    count = x.shape[1]
    lower = np.array(LOWER)
    upper = np.array(UPPER)
    average = x.mean(axis=0)

    theta = np.zeros((count, 4))
    best = np.full(count, np.inf)
    for alpha in START_ALPHA:
        for persistence in START_PERSISTENCE:
            trial = np.column_stack([average, np.full(count, 1.0 - persistence),
                                     np.full(count, persistence), np.full(count, alpha / persistence)])
            resid, _, variance = _variances(x, backcast, trial)
            loss = _loss(resid, variance)
            better = loss < best
            theta[better] = trial[better]
            best[better] = loss[better]

    loss, grad, info = _derivatives(x, backcast, theta)
    damping = np.full(count, 1e-3)
    active = np.isfinite(loss)
    converged = np.zeros(count, dtype=bool)
    for _ in range(MAX_ITER):
        idx = np.flatnonzero(active)
        if idx.size == 0:
            break
        at = theta[idx]
        slope = grad[idx]
        free = ~(((at <= lower) & (slope > 0.0)) | ((at >= upper) & (slope < 0.0)))
        slope = np.where(free, slope, 0.0)
        flat = np.abs(slope).max(axis=1) < GRAD_TOL
        converged[idx[flat]] = True
        active[idx[flat]] = False
        idx, at, slope, free = idx[~flat], at[~flat], slope[~flat], free[~flat]
        if idx.size == 0:
            break

        matrix = info[idx] * (free[:, :, None] & free[:, None, :])
        diagonal = np.einsum("kii->ki", matrix)  # writable view
        diagonal += np.where(free, damping[idx][:, None] * (diagonal + 1.0) + 1e-8, 1.0)
        step = np.linalg.solve(matrix, -slope[:, :, None])[:, :, 0]
        trial = np.clip(at + step, lower, upper)
        new_loss, new_grad, new_info = _derivatives(np.ascontiguousarray(x[:, idx]), backcast[idx], trial)

        better = new_loss < loss[idx]
        done = better & (loss[idx] - new_loss < LIKELIHOOD_TOL) & (damping[idx] <= 1.0)
        accepted = idx[better]
        theta[accepted] = trial[better]
        loss[accepted] = new_loss[better]
        grad[accepted] = new_grad[better]
        info[accepted] = new_info[better]
        damping[idx] = np.where(better, np.maximum(damping[idx] * 0.2, 1e-7), damping[idx] * 10.0)

        stalled = damping[idx] > 1e10
        converged[idx[done | (stalled & (np.abs(slope).max(axis=1) < STALL_GRAD_TOL))]] = True
        active[idx[done | stalled]] = False
    return theta, converged


def _volatility(returns: np.ndarray) -> np.ndarray:
    """Annualised volatility forecast of each column of daily simple returns."""
    sigma = returns.std(axis=0, ddof=1) * math.sqrt(252.0)  # fallback
    percent = 100.0 * returns
    scale = percent.std(axis=0)
    usable = np.flatnonzero(scale > 0.0)
    weight = BACKCAST_DECAY ** np.arange(BACKCAST_DAYS)
    weight = weight / weight.sum()
    for start in range(0, usable.size, CHUNK):
        cols = usable[start:start + CHUNK]
        x = np.ascontiguousarray(percent[:, cols] / scale[cols])
        demeaned = x[:BACKCAST_DAYS] - x.mean(axis=0)
        backcast = (weight[:, None] * demeaned ** 2).sum(axis=0)
        theta, converged = _fit(x, backcast)

        _, omega, persistence, share = theta.T
        resid, _, variance = _variances(x, backcast, theta)
        ahead = omega + persistence * share * resid[-1] ** 2 + persistence * (1.0 - share) * variance[-1]
        total = ahead.copy()
        for _ in range(HORIZON - 1):
            ahead = omega + persistence * ahead
            total += ahead
        fitted = np.sqrt(total) * scale[cols] / 100.0 * math.sqrt(252.0 / HORIZON)
        good = converged & np.isfinite(fitted) & (fitted > 0.0)
        sigma[cols[good]] = fitted[good]
    return sigma


def _candidates(closes: np.ndarray, reviews: np.ndarray) -> np.ndarray:
    """Candidate equity exposure (reviews x ETFs), rules 3 to 5."""
    returns = closes[1:] / closes[:-1] - 1.0
    average = np.array([closes[i - SMA_DAYS + 1:i + 1].mean(axis=0) for i in reviews])
    below = closes[reviews] < average
    candidate = np.full(below.shape, MIN_EXPOSURE)
    rows, cols = np.nonzero(~below)
    if rows.size:
        windows = np.column_stack([returns[reviews[r] - RETURNS:reviews[r], c] for r, c in zip(rows, cols)])
        sigma = _volatility(windows)
        raw = np.full(sigma.shape, MAX_EXPOSURE)
        positive = sigma > 0.0
        raw[positive] = TARGET_VOL / sigma[positive]
        candidate[rows, cols] = np.clip(raw, MIN_EXPOSURE, MAX_EXPOSURE)
    return candidate


class Strategy(BaseStrategy):
    universe = ETFS + [BOND, BILLS]
    rebalance = "D"
    lookback = RETURNS + 1
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < RETURNS + 1:
            return None
        month = prices.index.year.to_numpy() * 12 + prices.index.month.to_numpy()
        last = len(prices) - 1
        if month[last] == month[last - 1]:
            return None

        firsts = np.flatnonzero(month[1:] != month[:-1]) + 1
        reviews = firsts[firsts >= RETURNS]
        filled = prices.ffill()
        closes = filled[ETFS].to_numpy(dtype=float)
        refuge_closes = {name: filled[name].to_numpy(dtype=float) for name in (BOND, BILLS)}
        candidates = _candidates(closes, reviews)

        sleeves = len(ETFS)
        target = np.full(sleeves, START_TARGET)
        etf_units = np.zeros(sleeves)
        refuge_units = np.zeros(sleeves)
        refuge = BILLS
        for k, i in enumerate(reviews):
            first = k == 0
            bond = refuge_closes[BOND]
            signal = BOND if bond[i] > bond[i - SMA_DAYS + 1:i + 1].mean() else BILLS
            changed = np.abs(candidates[k] - target) >= BAND - BAND_TOL
            target = np.where(changed, candidates[k], target)

            if first:
                value = np.full(sleeves, 1.0 / sleeves)
                etf_value = target * value
                refuge_value = value - etf_value
                trade = True
            else:
                etf_value = etf_units * closes[i]
                refuge_value = refuge_units * refuge_closes[refuge][i]
                value = etf_value + refuge_value
                etf_value = np.where(changed, target * value, etf_value)
                refuge_value = np.where(changed, value - target * value, refuge_value)
                trade = bool(changed.any()) or signal != refuge

            total = value.sum()
            etf_weight = etf_value / total
            refuge_weight = refuge_value / total

            if i == last:
                break
            if trade:
                fill = i + 1
                nav = 1.0
                if not first:
                    nav = float((etf_units * closes[fill] + refuge_units * refuge_closes[refuge][fill]).sum())
                etf_units = etf_weight * nav / closes[fill]
                refuge_units = refuge_weight * nav / refuge_closes[signal][fill]
                refuge = signal

        if not trade and ctx.holdings:
            return None
        result = {ticker: float(etf_weight[j]) for j, ticker in enumerate(ETFS)}
        result[BOND] = 0.0
        result[BILLS] = 0.0
        result[signal] = float(refuge_weight.sum())
        return result
