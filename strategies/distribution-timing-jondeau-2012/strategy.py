"""Distribution timing across five stock markets.

Paper: Jondeau, E. and Rockinger, M. (2012), "On the Importance of Time
Variability in Higher Moments for Asset Allocation", Journal of Financial
Econometrics. doi:10.1093/jjfinec/nbr006

Rules (meta.json "rules"):
1. Universe: SPY, EWJ, EWU, EWG, EWQ. Decide on the last session of each week.
2. Weekly returns: take the adjusted close on the last session of each week, up
   to and including the decision date, and compute simple week-on-week returns.
   Use the most recent 130 weekly returns. If fewer than 130 are available for
   any ETF, hold no position.
3. Expected return: for each non-US ETF, run an OLS regression over the window of
   its weekly return on a constant, its own return of the previous week and SPY's
   return of the previous week. For SPY, use only a constant and its own
   previous-week return. With 130 returns this gives 129 observations. The
   forecast for next week (mu) is the fitted equation applied to the latest
   week's returns. The residuals are e_t.
4. Volatility: for each ETF, fit a GARCH(1,1) to its 129 residuals with variance
   targeting: h_t = v*(1-a-b) + a*e_{t-1}^2 + b*h_{t-1}, where v is the mean
   squared residual and h_1 = v. Choose a from 0.00, 0.02, ..., 0.20 and b from
   0.50, 0.55, ..., 0.90, 0.92, 0.94, 0.96, 0.98, keeping only a+b <= 0.995.
   Pick the pair with the highest Gaussian log-likelihood. The next-week
   variance forecast is h_{T+1} from the same recursion.
5. Shape of the distribution: form the standardised residuals
   z_t = e_t / sqrt(h_t) as 129 joint five-market vectors. Give each an
   exponential weight with a half-life of 52 weeks (newest weighted most), with
   weights summing to 1. Re-centre and rescale each market's z so that its
   weighted mean is 0 and its weighted variance is 1.
6. Return scenarios for next week: for each past week s, the scenario return of
   market i is mu_i + sqrt(h_{i,T+1}) * z_{i,s}, with probability equal to that
   week's weight.
7. Objective: for portfolio weights w, the scenario portfolio return is
   r_s = sum_i w_i * scenario_{i,s}. Let m1 be its weighted mean and m2, m3, m4
   its weighted second, third and fourth central moments. With relative risk
   aversion g = 5, maximise
   m1 - (g/2)*m2 + (g*(g+1)/6)*m3 - (g*(g+1)*(g+2)/24)*m4. Cash earns zero.
8. Constraints: each weight lies between -1 and +1, and the sum of absolute
   weights is at most 2. Long and short positions are allowed, and there is no
   full-investment constraint; any unused capital stays in cash.
9. Trade to the optimal weights and hold them until the next weekly decision.

Implementation notes
* Weeks are calendar weeks (Monday to Sunday); each week's close is its last row
  in the window. The decision date's close ends the current week (on the engine's
  forced initial decision, which may be mid-week, it stands in for the week end).
* lookback = 660 sessions always spans at least the 131 weekly closes needed.
* GARCH ties go to the first pair in grid order (a ascending, then b).
* The objective is concave, so it is maximised by deterministic projected
  gradient ascent from w = 0 with a backtracking line search. The projection
  onto the box and the gross limit is soft-thresholding then clipping, with the
  threshold solved exactly on the piecewise-linear total.
* The gross limit is shaved by 1e-9 so rounding cannot push it above 2.
* No position is held if any input is missing or any variance is zero.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["SPY", "EWJ", "EWU", "EWG", "EWQ"]
US = 0  # column of SPY in TICKERS

N_RETURNS = 130
HALF_LIFE = 52.0

A_GRID = [k / 100 for k in range(0, 21, 2)]
B_GRID = [k / 100 for k in [*range(50, 91, 5), 92, 94, 96, 98]]
GARCH_PAIRS = [(a, b) for a in A_GRID for b in B_GRID if a + b <= 0.995]

GAMMA = 5.0
C2 = GAMMA / 2.0
C3 = GAMMA * (GAMMA + 1.0) / 6.0
C4 = GAMMA * (GAMMA + 1.0) * (GAMMA + 2.0) / 24.0

MAX_ABS = 1.0
MAX_GROSS = 2.0 - 1e-9
MAX_ITER = 500
MAX_BACKTRACK = 60
START_STEP = 100.0
TOLERANCE = 1e-12


def _forecast_means(returns: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Next-week mean forecasts and the OLS residuals of each market."""
    n_obs, n_assets = returns.shape[0] - 1, returns.shape[1]
    mu = np.zeros(n_assets)
    resid = np.zeros((n_obs, n_assets))
    for i in range(n_assets):
        lags = [i] if i == US else [i, US]
        x = np.column_stack([np.ones(n_obs), returns[:-1][:, lags]])
        y = returns[1:, i]
        beta = np.linalg.lstsq(x, y, rcond=None)[0]
        resid[:, i] = y - x @ beta
        mu[i] = beta[0] + returns[-1, lags] @ beta[1:]
    return mu, resid


def _fit_garch(e: np.ndarray) -> tuple[np.ndarray, float] | None:
    """Variance-targeted GARCH(1,1) by grid search: (h_1..h_T, h_{T+1})."""
    e2 = e ** 2
    v = float(e2.mean())
    if not v > 0.0:
        return None
    a = np.array([pair[0] for pair in GARCH_PAIRS])
    b = np.array([pair[1] for pair in GARCH_PAIRS])
    omega = v * (1.0 - a - b)
    h = np.empty((len(e), len(GARCH_PAIRS)))
    h[0] = v
    for t in range(1, len(e)):
        h[t] = omega + a * e2[t - 1] + b * h[t - 1]
    log_lik = -0.5 * (np.log(h) + e2[:, None] / h).sum(axis=0)
    best = int(np.argmax(log_lik))  # first maximum in grid order
    h_next = omega[best] + a[best] * e2[-1] + b[best] * h[-1, best]
    return h[:, best], float(h_next)


def _project(y: np.ndarray) -> np.ndarray:
    """Euclidean projection onto {|x_i| <= 1, sum |x_i| <= MAX_GROSS}."""
    size = np.abs(y)
    if np.minimum(size, MAX_ABS).sum() <= MAX_GROSS:
        return np.clip(y, -MAX_ABS, MAX_ABS)
    knots = np.sort(np.concatenate(([0.0], size, np.maximum(size - MAX_ABS, 0.0))))
    totals = np.clip(size[None, :] - knots[:, None], 0.0, MAX_ABS).sum(axis=1)
    threshold = np.interp(MAX_GROSS, totals[::-1], knots[::-1])
    return np.sign(y) * np.clip(size - threshold, 0.0, MAX_ABS)


def _utility(w: np.ndarray, mean: np.ndarray, dev: np.ndarray, p: np.ndarray) -> float:
    """Fourth-order approximation of expected utility."""
    d = dev @ w
    return float(mean @ w - C2 * (p @ d ** 2) + C3 * (p @ d ** 3) - C4 * (p @ d ** 4))


def _optimise(scenarios: np.ndarray, p: np.ndarray) -> np.ndarray:
    """Projected gradient ascent from zero with backtracking line search."""
    mean = p @ scenarios
    dev = scenarios - mean
    w = np.zeros(scenarios.shape[1])
    value = _utility(w, mean, dev, p)
    step = START_STEP
    for _ in range(MAX_ITER):
        d = dev @ w
        slope = -2.0 * C2 * d + 3.0 * C3 * d ** 2 - 4.0 * C4 * d ** 3
        grad = mean + dev.T @ (p * slope)
        step *= 2.0
        for _ in range(MAX_BACKTRACK):
            candidate = _project(w + step * grad)
            move = candidate - w
            new_value = _utility(candidate, mean, dev, p)
            if new_value >= value + grad @ move - (move @ move) / (2.0 * step):
                break
            step *= 0.5
        else:
            break
        gain = new_value - value
        if gain <= 0.0:
            break
        w, value = candidate, new_value
        if gain < TOLERANCE:
            break
    return w


class Strategy(BaseStrategy):
    universe = ["SPY", "EWJ", "EWU", "EWG", "EWQ"]
    rebalance = "W"
    lookback = 660

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in TICKERS}

        weeks = prices.index.to_period("W")
        weekly = prices.loc[~weeks.duplicated(keep="last"), TICKERS]
        if len(weekly) < N_RETURNS + 1:
            return flat
        closes = weekly.iloc[-(N_RETURNS + 1):].to_numpy(dtype=float)
        returns = closes[1:] / closes[:-1] - 1.0
        if not np.isfinite(returns).all():
            return flat

        mu, resid = _forecast_means(returns)

        h = np.zeros_like(resid)
        h_next = np.zeros(len(TICKERS))
        for i in range(len(TICKERS)):
            fit = _fit_garch(resid[:, i])
            if fit is None:
                return flat
            h[:, i], h_next[i] = fit

        z = resid / np.sqrt(h)
        age = np.arange(len(z) - 1, -1, -1)
        p = 0.5 ** (age / HALF_LIFE)
        p = p / p.sum()
        z_mean = p @ z
        z_var = p @ (z - z_mean) ** 2
        if not (z_var > 0.0).all():
            return flat
        z = (z - z_mean) / np.sqrt(z_var)

        scenarios = mu + np.sqrt(h_next) * z
        best = _optimise(scenarios, p)
        return {t: float(best[i]) for i, t in enumerate(TICKERS)}
