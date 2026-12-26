"""Annual shrinkage max-Sharpe sector portfolio, hedged with the index.

Paper: Shetty, S. (2026), "Mean-Variance Optimization of NSE Large Cap
Portfolios - A Seven Cycle Out-of-Sample Test against Nifty 50 TRI (2019-2026)",
SSRN. doi:10.2139/ssrn.7682542

Rules (meta.json "rules"):
1. Universe: ten sector ETFs (XLB, XLE, XLF, XLI, XLK, XLP, XLRE, XLU, XLV,
   XLY). SPY is used only for the hedge and does not enter the optimisation.
2. The portfolio is formed once a year, at the close of the last session of
   March. It is also formed at the first decision of the backtest if no position
   is held yet. At every other month-end, return no change, so positions drift
   without rebalancing.
3. Estimation window: the most recent daily simple returns for which all ten
   ETFs have prices, up to 700 returns (about three years). If fewer than 500
   are available, hold no position.
4. Expected returns: take each ETF's mean daily return over the window, then
   replace it with 0.5 times its own mean plus 0.5 times the average of the ten
   means.
5. Covariance: Ledoit-Wolf (2004) shrinkage of the daily sample covariance
   matrix towards a scaled identity matrix (the average variance on the
   diagonal), with the shrinkage intensity estimated from the same window.
6. Choose weights w that maximise (w' mu) / sqrt(w' Sigma w), with a risk-free
   rate of zero, subject to the weights summing to 1 and each weight lying
   between 0.01 and 0.25.
7. If no feasible portfolio has a positive expected return, use the
   minimum-variance weights under the same constraints instead.
8. Target positions: each sector ETF at its optimised weight (100% of NAV long
   in total) and SPY at -1.00 (100% of NAV short). Gross exposure is 2.

Implementation notes
* "No position held yet" is read from ctx.holdings: a call with empty holdings
  forms the portfolio, whatever the month.
* lookback = 701 rows gives the 700 returns. Because XLRE starts in late 2015,
  the engine's late-start rule may begin the backtest after January 2018, once
  701 prices exist for every ETF.
* The optimiser is projected gradient ascent with a backtracking step. The
  projection onto {sum w = 1, 0.01 <= w <= 0.25} bisects on a shift and clips.
  It starts from equal weights, or from the highest-return feasible portfolio if
  equal weights do not have a positive expected return (the Sharpe ratio is only
  well behaved where the expected return is positive).
* Sector weights are scaled by (1 - 1e-12) so that floating-point rounding
  cannot push gross exposure above 2.
"""
from __future__ import annotations

from typing import Callable

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SECTORS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLRE", "XLU", "XLV", "XLY"]
HEDGE = "SPY"
HEDGE_WEIGHT = -1.0
FORMATION_MONTH = 3
MAX_RETURNS = 700
MIN_RETURNS = 500
MEAN_SHRINK = 0.5
MIN_WEIGHT = 0.01
MAX_WEIGHT = 0.25

MAX_ITERATIONS = 5000
BISECTIONS = 60
MIN_STEP = 1e-12
TOLERANCE = 1e-10
ARMIJO = 1e-4
ROUNDING_GUARD = 1.0 - 1e-12


def _project(v: np.ndarray) -> np.ndarray:
    """Euclidean projection onto {sum w = 1, MIN_WEIGHT <= w <= MAX_WEIGHT}."""
    low = float(v.min()) - MAX_WEIGHT
    high = float(v.max()) - MIN_WEIGHT
    for _ in range(BISECTIONS):
        mid = 0.5 * (low + high)
        if np.clip(v - mid, MIN_WEIGHT, MAX_WEIGHT).sum() > 1.0:
            low = mid
        else:
            high = mid
    return np.clip(v - 0.5 * (low + high), MIN_WEIGHT, MAX_WEIGHT)


def _ascend(
    start: np.ndarray,
    value: Callable[[np.ndarray], float],
    gradient: Callable[[np.ndarray], np.ndarray],
) -> np.ndarray:
    """Projected gradient ascent with a backtracking step size."""
    w = start
    best = value(w)
    step = 1.0
    for _ in range(MAX_ITERATIONS):
        grad = gradient(w)
        improved = False
        while step > MIN_STEP:
            candidate = _project(w + step * grad)
            score = value(candidate)
            if score > best and score >= best + ARMIJO * float(grad @ (candidate - w)):
                improved = True
                break
            step *= 0.5
        if not improved:
            break
        moved = float(np.abs(candidate - w).max())
        w, best = candidate, score
        if moved < TOLERANCE:
            break
        step *= 2.0
    return w


def _max_return_weights(mu: np.ndarray) -> np.ndarray:
    """Feasible weights with the highest expected return (greedy fill)."""
    w = np.full(len(mu), MIN_WEIGHT)
    spare = 1.0 - MIN_WEIGHT * len(mu)
    for i in np.argsort(-mu, kind="stable"):
        add = min(MAX_WEIGHT - MIN_WEIGHT, spare)
        w[i] += add
        spare -= add
    return w


def _ledoit_wolf(returns: np.ndarray) -> np.ndarray:
    """Ledoit-Wolf (2004) shrinkage towards a scaled identity matrix."""
    t, n = returns.shape
    x = returns - returns.mean(axis=0)
    sample = x.T @ x / t
    target = np.eye(n) * (np.trace(sample) / n)
    d2 = float(((sample - target) ** 2).sum())
    if d2 <= 0.0:
        return sample
    outer = x[:, :, None] * x[:, None, :]
    b2 = min(d2, float(((outer - sample) ** 2).sum()) / t ** 2)
    intensity = b2 / d2
    return intensity * target + (1.0 - intensity) * sample


def _optimise(mu: np.ndarray, sigma: np.ndarray) -> np.ndarray:
    """Max-Sharpe weights, or minimum variance if no return can be positive."""
    equal = np.full(len(mu), 1.0 / len(mu))
    highest = _max_return_weights(mu)

    if float(highest @ mu) <= 0.0:
        scale = float(np.trace(sigma)) / len(mu)
        return _ascend(
            equal,
            lambda w: -float(w @ sigma @ w) / scale,
            lambda w: -2.0 * (sigma @ w) / scale,
        )

    def sharpe(w: np.ndarray) -> float:
        return float(w @ mu) / float(np.sqrt(w @ sigma @ w))

    def sharpe_gradient(w: np.ndarray) -> np.ndarray:
        vol = float(np.sqrt(w @ sigma @ w))
        return mu / vol - float(w @ mu) * (sigma @ w) / vol ** 3

    start = equal if float(equal @ mu) > 0.0 else highest
    return _ascend(start, sharpe, sharpe_gradient)


class Strategy(BaseStrategy):
    universe = SECTORS + [HEDGE]
    rebalance = "M"
    lookback = MAX_RETURNS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if ctx.date.month != FORMATION_MONTH and ctx.holdings:
            return None

        sector_prices = prices[SECTORS]
        daily = (sector_prices / sector_prices.shift(1) - 1.0).dropna().iloc[-MAX_RETURNS:]
        if len(daily) < MIN_RETURNS:
            return {}

        returns = daily.to_numpy(dtype=float)
        means = returns.mean(axis=0)
        mu = (1.0 - MEAN_SHRINK) * means + MEAN_SHRINK * means.mean()
        sigma = _ledoit_wolf(returns)

        optimal = _optimise(mu, sigma) * ROUNDING_GUARD
        target = {ticker: float(weight) for ticker, weight in zip(SECTORS, optimal)}
        target[HEDGE] = HEDGE_WEIGHT
        return target
