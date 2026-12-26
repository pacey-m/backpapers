"""Volatility timing with a time-varying long-run variance, hedged with SPY.

Paper: Amado, C. and Teräsvirta, T. (2014), "Conditional Correlation Models of
Autoregressive Conditional Heteroscedasticity With Nonstationary GARCH
Equations", Journal of Business and Economic Statistics 32(1), 69-87.
doi:10.1080/07350015.2013.847376

Rules (meta.json "rules"):
1. On the last session of each week, take the S&P 500 members of that date. A
   stock is eligible if it has a complete history of the latest 481 adjusted
   closes, giving 480 daily simple returns. SPY is not part of the stock
   selection.
2. For each eligible stock, subtract the 480-session mean from its returns. Call
   the results r_t, and set rescaled time t = 1/480, 2/480, ..., 1.
3. Long-run variance: for every location c in {0.10, 0.15, ..., 0.90} and slope
   gamma in {10, 30, 100}, form the logistic transition
   G_t = 1 / (1 + exp(-gamma * (t - c))). Regress r_t squared on a constant and
   G_t by ordinary least squares, and take the fitted values as g_t, floored at
   0.05 times the mean of r_t squared.
4. Add a constant candidate, g_t equal to the mean of r_t squared. For each
   stock keep the candidate with the lowest sum over t of
   log(g_t) + r_t^2 / g_t.
5. Multiply the chosen g_t by the mean of r_t^2 / g_t, so that the standardised
   returns z_t = r_t / sqrt(g_t) have a mean square of 1.
6. Short-run variance: run a GARCH(1,1) filter with fixed parameters on z_t,
   starting at h_1 = 1 and updating h_(t+1) = 0.05 + 0.05 * z_t^2 + 0.90 * h_t
   up to h_481.
7. The variance forecast of a stock is g_480 (the last long-run value, held
   flat) times h_481.
8. Long leg: give each eligible stock a weight proportional to
   1 / forecast variance, with weights summing to 1. Cap each weight at 0.02 and
   redistribute the excess proportionally among uncapped stocks until no weight
   exceeds the cap.
9. Hedge: compute the daily returns of the long leg over the latest 252 sessions
   using the current weights held constant, and estimate its beta to SPY's daily
   returns by ordinary least squares. Set the SPY weight to minus that beta, with
   the beta limited to the range 0 to 1.
10. Hold these weights until the next weekly rebalance. Any remaining capital
    stays in cash.

Implementation notes
* Stocks with a zero or non-finite return variance are skipped. Missing prices
  are not filled.
* With fewer than 50 eligible stocks the 0.02 cap cannot be met with a fully
  invested long leg, so nothing is held. The same applies if SPY's beta cannot
  be estimated.
* Ties between long-run candidates go to the first one: the constant, then c in
  ascending order and, within each c, gamma in ascending order.
* The hedge regression uses the raw (not demeaned) simple returns and includes
  an intercept.
* The long weights are shrunk by a factor of 1 - 1e-12 so that floating-point
  rounding cannot push gross exposure above 2.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HEDGE = "SPY"
WINDOW = 480
LOCATIONS = [k / 100.0 for k in range(10, 95, 5)]
SLOPES = [10.0, 30.0, 100.0]
FLOOR = 0.05
GARCH_OMEGA = 0.05
GARCH_ALPHA = 0.05
GARCH_BETA = 0.90
CAP = 0.02
MIN_STOCKS = 50
BETA_WINDOW = 252
MIN_HEDGE_BETA = 0.0
MAX_HEDGE_BETA = 1.0
ROUNDING_GUARD = 1.0 - 1e-12


def long_run_variance(squared: np.ndarray) -> np.ndarray:
    """Chosen and rescaled g_t (sessions x stocks) from squared demeaned returns."""
    sessions = squared.shape[0]
    time = np.arange(1, sessions + 1) / sessions
    mean_sq = squared.mean(axis=0)
    floor = FLOOR * mean_sq

    best_g = np.tile(mean_sq, (sessions, 1))
    best_loss = (np.log(best_g) + squared / best_g).sum(axis=0)

    for location in LOCATIONS:
        for slope in SLOPES:
            transition = 1.0 / (1.0 + np.exp(-slope * (time - location)))
            centred = transition - transition.mean()
            coef = (centred @ squared) / (centred @ centred)
            g = np.maximum(mean_sq + np.outer(centred, coef), floor)
            loss = (np.log(g) + squared / g).sum(axis=0)
            better = loss < best_loss
            best_g[:, better] = g[:, better]
            best_loss = np.where(better, loss, best_loss)

    return best_g * (squared / best_g).mean(axis=0)


def variance_forecast(returns: np.ndarray) -> np.ndarray:
    """Forecast variance per stock: last long-run value times h_481."""
    squared = (returns - returns.mean(axis=0)) ** 2
    g = long_run_variance(squared)
    z_sq = squared / g
    h = np.ones(returns.shape[1])
    for row in z_sq:
        h = GARCH_OMEGA + GARCH_ALPHA * row + GARCH_BETA * h
    return g[-1] * h


def capped_inverse_weights(variance: np.ndarray) -> np.ndarray:
    """Inverse-variance weights summing to 1, none above CAP."""
    inverse = 1.0 / variance
    weights = inverse / inverse.sum()
    capped = np.zeros(len(inverse), dtype=bool)
    while True:
        over = (weights > CAP) & ~capped
        if not over.any():
            return weights
        capped = capped | over
        free = ~capped
        weights = np.full(len(inverse), CAP)
        if free.any():
            remaining = 1.0 - CAP * capped.sum()
            weights[free] = remaining * inverse[free] / inverse[free].sum()


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "W"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < WINDOW + 1 or HEDGE not in prices.columns:
            return {}
        window = prices.iloc[-(WINDOW + 1):]

        stocks = [t for t in window.columns if t != HEDGE]
        closes = window[stocks].to_numpy(dtype=float)
        complete = (np.isfinite(closes) & (closes > 0.0)).all(axis=0)
        names = [t for t, ok in zip(stocks, complete) if ok]
        closes = closes[:, complete]
        returns = closes[1:] / closes[:-1] - 1.0

        spread = returns.var(axis=0)
        usable = np.isfinite(spread) & (spread > 0.0)
        names = [t for t, ok in zip(names, usable) if ok]
        returns = returns[:, usable]
        if len(names) < MIN_STOCKS:
            return {}

        variance = variance_forecast(returns)
        valid = np.isfinite(variance) & (variance > 0.0)
        names = [t for t, ok in zip(names, valid) if ok]
        returns = returns[:, valid]
        if len(names) < MIN_STOCKS:
            return {}
        long_weights = capped_inverse_weights(variance[valid])

        hedge_closes = window[HEDGE].to_numpy(dtype=float)[-(BETA_WINDOW + 1):]
        market = hedge_closes[1:] / hedge_closes[:-1] - 1.0
        long_leg = returns[-BETA_WINDOW:] @ long_weights
        market_dev = market - market.mean()
        market_ss = float(market_dev @ market_dev)
        if not np.isfinite(market_ss) or market_ss <= 0.0:
            return {}
        beta = float(market_dev @ (long_leg - long_leg.mean())) / market_ss
        if not np.isfinite(beta):
            return {}
        beta = min(max(beta, MIN_HEDGE_BETA), MAX_HEDGE_BETA)

        target = {t: float(w) * ROUNDING_GUARD for t, w in zip(names, long_weights)}
        target[HEDGE] = -beta
        return target
