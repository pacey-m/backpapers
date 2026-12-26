"""Tail-risk optimised energy stocks, hedged with the sector (EVT-CVaR).

Paper: Karmakar, M. and Paul, S. (2023), "Downside Risk and Portfolio
Optimization of Energy Stocks: A Study on the Extreme Value Theory and the Vine
Copula Approach", The Energy Journal 44(2). doi:10.5547/01956574.44.2.mkar

Rules (meta.json "rules"):
1. Decide on the last session of each week. Use the adjusted daily closes of the
   S&P 500 members on that date and of XLE.
2. Eligible stocks are current members with a complete price history over the
   last 501 sessions (500 daily returns).
3. Identify energy stocks from prices: compute each eligible stock's correlation
   of daily returns with XLE over the last 252 sessions, and keep the 10 stocks
   with the highest correlation.
4. For each of the 10 stocks, use its 500 daily log returns. Fit an AR(1) mean
   by ordinary least squares, then a GARCH(1,1) to the AR residuals by Gaussian
   quasi-maximum likelihood with variance targeting (long-run variance = sample
   variance of the residuals). Search a grid of alpha from 0.02 to 0.20 in steps
   of 0.02 and beta from 0.70 to 0.98 in steps of 0.01, keeping only
   alpha + beta <= 0.995. Start the variance recursion at the sample variance.
5. Divide each AR residual by its fitted conditional volatility to get
   standardised residuals. Forecast next-session mean and volatility from the
   fitted AR(1) and GARCH equations.
6. Model each tail of each stock's standardised residuals with a generalised
   Pareto distribution. The threshold leaves 10% of observations (50) in the
   tail. Estimate shape and scale by probability-weighted moments on the
   exceedances.
7. Build 500 joint scenarios, one per historical date, so that the stocks'
   observed co-movement is kept. Within each stock, a residual among the 50
   lowest or 50 highest is replaced by the fitted Pareto quantile at its
   empirical probability rank/(n+1), with tail probability 0.10. The other
   residuals are unchanged.
8. Turn each scenario into a next-session simple return for every stock:
   exp(forecast mean + forecast volatility x residual) - 1.
9. Choose long-only stock weights summing to 1 that minimise the 95% Conditional
   Value-at-Risk of the portfolio over the 500 scenarios (the average of the
   worst 5% of losses). There is no return target and no per-stock cap.
10. Target weights: the optimised weights in the 10 stocks (total +100% of NAV)
    and -100% in XLE. All other stocks have zero weight. Gross exposure is 200%.
11. If fewer than 10 eligible stocks or insufficient XLE history are available,
    hold no position.

Implementation notes
* "Daily returns" in the correlation are simple returns. 252 returns need 253
  closes, which is also the XLE history required. Ties are broken by ticker.
* An AR(1) fit on 500 returns leaves 499 residuals, so there are n = 499
  scenarios, not 500. Each tail holds round(0.10 * 499) = 50 points, the
  threshold is the 51st most extreme residual, and the CVaR tail is the worst
  ceil(0.05 * 499) = 25 scenarios.
* The sample variance uses ddof = 1.
* Numerical safeguards for the Pareto fit: the shape is clipped to
  [-0.5, 0.5]; if the scale is not positive and finite, that tail keeps its
  empirical residuals.
* CVaR is minimised by a deterministic projected subgradient method on the
  simplex (equal-weight start, 2000 iterations, step 0.05 / sqrt(iteration),
  best iterate kept). The subgradient is centred before it is scaled to unit
  length; centring does not change the simplex projection, but it keeps the
  common component of the losses from shrinking the effective step.
* Stock weights are scaled to a hair below 1 so that rounding cannot push gross
  exposure above 2.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HEDGE = "XLE"
N_RETURNS = 500
CORR_WINDOW = 252
N_STOCKS = 10
TAIL_PROB = 0.10
CVAR_TAIL = 0.05
XI_LIMIT = 0.5
ITERATIONS = 2000
STEP = 0.05

# (alpha, beta) grid, built in whole percent so that alpha + beta <= 0.995 is exact.
GARCH_GRID = tuple(
    (a / 100.0, b / 100.0)
    for a in range(2, 21, 2)
    for b in range(70, 99)
    if a + b <= 99.5
)


def _select_energy(window: pd.DataFrame) -> list[str]:
    """The N_STOCKS eligible stocks most correlated with XLE, or [] if too few."""
    stocks = window.drop(columns=HEDGE)
    complete = (np.isfinite(stocks) & (stocks > 0.0)).all(axis=0)
    names = sorted(stocks.columns[complete.to_numpy()])
    if len(names) < N_STOCKS:
        return []
    closes = window[names + [HEDGE]].to_numpy(dtype=float)[-(CORR_WINDOW + 1):]
    returns = closes[1:] / closes[:-1] - 1.0
    dev = returns - returns.mean(axis=0)
    norm = np.sqrt((dev ** 2).sum(axis=0))
    with np.errstate(invalid="ignore", divide="ignore"):
        corr = (dev[:, :-1].T @ dev[:, -1]) / (norm[:-1] * norm[-1])
    order = np.argsort(-corr, kind="stable")
    ranked = [names[i] for i in order if np.isfinite(corr[i])]
    return ranked[:N_STOCKS] if len(ranked) >= N_STOCKS else []


def _gpd_pwm(excess: np.ndarray) -> tuple[float, float] | None:
    """(shape, scale) from probability-weighted moments; excess sorted ascending."""
    k = len(excess)
    j = np.arange(1, k + 1)
    b0 = float(excess.mean())
    a1 = float(((k - j) / (k - 1) * excess).mean())
    denom = b0 - 2.0 * a1
    if denom == 0.0:
        return None
    xi = 2.0 - b0 / denom
    scale = 2.0 * b0 * a1 / denom
    if not math.isfinite(xi) or not math.isfinite(scale) or scale <= 0.0:
        return None
    return min(max(xi, -XI_LIMIT), XI_LIMIT), scale


def _gpd_excess(tail_p: np.ndarray, xi: float, scale: float) -> np.ndarray:
    """Distance beyond the threshold at tail probabilities ``tail_p``."""
    ratio = tail_p / TAIL_PROB
    if abs(xi) < 1e-6:
        return -scale * np.log(ratio)
    return scale / xi * (ratio ** (-xi) - 1.0)


def _pareto_tails(z: np.ndarray) -> np.ndarray:
    """Replace both tails of one stock's residuals by GPD quantiles, keeping dates."""
    n = len(z)
    k = round(TAIL_PROB * n)
    order = np.argsort(z, kind="stable")
    ranked = z[order]
    prob = np.arange(1, n + 1) / (n + 1)
    adjusted = ranked.copy()

    low = ranked[k]
    fit = _gpd_pwm((low - ranked[:k])[::-1])
    if fit is not None:
        adjusted[:k] = low - _gpd_excess(prob[:k], *fit)

    high = ranked[n - k - 1]
    fit = _gpd_pwm(ranked[n - k:] - high)
    if fit is not None:
        adjusted[n - k:] = high + _gpd_excess(1.0 - prob[n - k:], *fit)

    result = np.empty(n)
    result[order] = adjusted
    return result


def _scenarios(closes: np.ndarray) -> np.ndarray:
    """Next-session simple-return scenarios (dates x stocks) from AR-GARCH-EVT."""
    returns = np.diff(np.log(closes), axis=0)
    lagged, current = returns[:-1], returns[1:]
    lag_dev = lagged - lagged.mean(axis=0)
    phi = (lag_dev * (current - current.mean(axis=0))).sum(axis=0) / (lag_dev ** 2).sum(axis=0)
    const = current.mean(axis=0) - phi * lagged.mean(axis=0)
    resid = current - const - phi * lagged
    n, n_stocks = resid.shape

    grid = np.array(GARCH_GRID)
    alpha = grid[:, [0]]
    beta = grid[:, [1]]
    sample_var = resid.var(axis=0, ddof=1)
    omega = (1.0 - alpha - beta) * sample_var
    squared = resid ** 2

    # var[t] is the conditional variance of resid[t]; var[n] is the forecast.
    var = np.empty((n + 1, len(grid), n_stocks))
    var[0] = sample_var
    for t in range(n):
        var[t + 1] = omega + alpha * squared[t] + beta * var[t]
    nll = (np.log(var[:n]) + squared[:, None, :] / var[:n]).sum(axis=0)
    best = np.argmin(nll, axis=0)
    fitted = var[:, best, np.arange(n_stocks)]

    z = resid / np.sqrt(fitted[:n])
    z = np.column_stack([_pareto_tails(z[:, i]) for i in range(n_stocks)])
    mean_next = const + phi * returns[-1]
    vol_next = np.sqrt(fitted[n])
    return np.exp(mean_next + vol_next * z) - 1.0


def _project_simplex(v: np.ndarray) -> np.ndarray:
    """Euclidean projection onto {w >= 0, sum(w) = 1}."""
    u = np.sort(v)[::-1]
    css = np.cumsum(u) - 1.0
    rho = np.nonzero(u - css / np.arange(1, len(v) + 1) > 0.0)[0][-1]
    return np.maximum(v - css[rho] / (rho + 1), 0.0)


def _min_cvar(scen: np.ndarray) -> np.ndarray:
    """Long-only, fully invested weights with the lowest 95% CVaR."""
    n, n_stocks = scen.shape
    m = math.ceil(CVAR_TAIL * n)
    w = np.full(n_stocks, 1.0 / n_stocks)
    best_w = w
    best_cvar = math.inf
    for iteration in range(1, ITERATIONS + 2):
        loss = -(scen @ w)
        tail = np.argpartition(loss, n - m)[n - m:]
        cvar = float(loss[tail].mean())
        if cvar < best_cvar:
            best_cvar, best_w = cvar, w
        if iteration > ITERATIONS:
            break
        grad = -scen[tail].mean(axis=0)
        grad = grad - grad.mean()
        length = float(np.linalg.norm(grad))
        if length == 0.0:
            break
        w = _project_simplex(w - STEP / math.sqrt(iteration) * grad / length)
    return best_w


class Strategy(BaseStrategy):
    universe = ["SP500", "XLE"]
    rebalance = "W"
    lookback = N_RETURNS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if HEDGE not in prices.columns or len(prices) < N_RETURNS + 1:
            return {}
        window = prices.iloc[-(N_RETURNS + 1):]
        hedge = window[HEDGE].to_numpy(dtype=float)[-(CORR_WINDOW + 1):]
        if not np.all(np.isfinite(hedge) & (hedge > 0.0)):
            return {}
        names = _select_energy(window)
        if not names:
            return {}
        scen = _scenarios(window[names].to_numpy(dtype=float))
        if not np.all(np.isfinite(scen)):
            return {}
        w = _min_cvar(scen)
        w = w * ((1.0 - 1e-9) / w.sum())
        target = {ticker: float(x) for ticker, x in zip(names, w)}
        target[HEDGE] = -1.0
        return target
