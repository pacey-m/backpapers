"""Crash sensitivity premium: long high lower-tail-dependence stocks, short low.

Paper: Chabi-Yo, F., Ruenzi, S. and Weigert, F. (2018), "Crash Sensitivity and
the Cross Section of Expected Stock Returns", Journal of Financial and
Quantitative Analysis. doi:10.1017/s0022109018000121

Rules (meta.json "rules"):
1. Decide on the last session of each month; positions are held until the next
   month-end decision.
2. Take the last 252 daily simple returns up to and including the decision date
   (253 adjusted closes) for SPY, the market, and for each S&P 500 member on that
   date. A stock is eligible if at least 200 of those days have both a stock
   return and a SPY return; use only those paired days, and let n be their
   number. SPY is not ranked.
3. For each eligible stock, turn its returns and the matching SPY returns into
   pseudo-observations u (stock) and v (market): rank within the n paired days
   (1 = lowest, average rank for ties) divided by n + 1.
4. Model the joint density of (u, v) as a mixture w1 * Clayton(theta1) +
   w2 * Gaussian(rho) + w3 * rotated (survival) Clayton(theta3), with
   non-negative weights summing to 1. Clayton density:
   (1+t) * (u*v)^(-t-1) * (u^-t + v^-t - 1)^(-2-1/t). The rotated Clayton
   density is the Clayton density evaluated at (1-u, 1-v). Gaussian density:
   with x and y the standard normal quantiles of u and v,
   exp(-(r^2*(x^2+y^2) - 2*r*x*y) / (2*(1-r^2))) / sqrt(1-r^2).
5. Fit by maximum likelihood on fixed grids: theta1 and theta3 each take 30
   log-spaced values from 0.05 to 10; rho takes the values -0.50 to 0.95 in
   steps of 0.05. Start at weights 1/3 each, theta1 = theta3 = the grid value
   closest to 1, and rho = 0.50. Repeat 20 times: (a) run 5 EM updates of the
   three weights with the parameters fixed; (b) for theta1, then rho, then
   theta3 in turn, set the parameter to the grid value that maximises the total
   log-likelihood of the mixture, holding everything else fixed.
6. The stock's lower tail dependence is LTD = w1 * 2^(-1/theta1).
7. Sort the eligible stocks by LTD (ties broken by ticker in alphabetical
   order). With k = floor(number of eligible stocks / 5), go long the k stocks
   with the highest LTD and short the k stocks with the lowest LTD. Weight
   stocks equally within each side: +1/k for each long and -1/k for each short,
   so the portfolio is 100% long and 100% short (gross 200%). All other stocks
   and SPY have weight 0.

Implementation notes
* Returns are computed without forward-filling missing prices.
* Ties in LTD: one ascending sort by (LTD, ticker); the short side is its first
  k names and the long side its last k.
* From the extraction notes (not in meta.rules): if fewer than 50 stocks are
  eligible, hold nothing.
* Average ranks are multiples of 0.5, so normal quantiles are tabulated on that
  half-step grid (bisection on math.erf). Tied ranks are not rounded.
* Each stock's densities are computed once for every grid value. Stocks with the
  same n are fitted together in small batches.
* The Clayton density is computed in logs; the mixture density is floored at
  1e-300 before taking logs. Grid ties go to the smallest grid value.
* The engine's forced initial decision need not be a month-end; the same rules
  are applied to the window ending on that date.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
WINDOW = 252
MIN_PAIRS = 200
MIN_ELIGIBLE = 50
QUANTILE = 5
OUTER_ITERATIONS = 20
EM_STEPS = 5
FLOOR = 1e-300
BATCH = 32

THETAS = np.geomspace(0.05, 10.0, 30)
RHOS = np.arange(-10, 20) / 20.0
THETA_START = int(np.argmin(np.abs(THETAS - 1.0)))
RHO_START = int(np.argmin(np.abs(RHOS - 0.50)))


def _normal_quantile(p: float) -> float:
    """Standard normal quantile by bisection on math.erf."""
    low, high = -10.0, 10.0
    for _ in range(60):
        mid = 0.5 * (low + high)
        if 0.5 * (1.0 + math.erf(mid / math.sqrt(2.0))) < p:
            low = mid
        else:
            high = mid
    return 0.5 * (low + high)


def _clayton(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Clayton density for every theta: (stocks, days) -> (stocks, grid, days)."""
    log_u = np.log(u)[:, None, :]
    log_v = np.log(v)[:, None, :]
    t = THETAS[None, :, None]
    log_sum = np.log1p(np.expm1(-t * log_u) + np.expm1(-t * log_v))
    return np.exp(np.log1p(t) - (t + 1.0) * (log_u + log_v) - (2.0 + 1.0 / t) * log_sum)


def _gaussian(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Gaussian copula density for every rho: (stocks, days) -> (stocks, grid, days)."""
    x = x[:, None, :]
    y = y[:, None, :]
    r = RHOS[None, :, None]
    q = 1.0 - r * r
    return np.exp(-(r * r * (x * x + y * y) - 2.0 * r * x * y) / (2.0 * q)) / np.sqrt(q)


def _best_index(density: np.ndarray, weight: np.ndarray, rest: np.ndarray) -> np.ndarray:
    """Grid index per stock that maximises the mixture log-likelihood."""
    mix = weight[:, None, None] * density + rest[:, None, :]
    return np.log(np.maximum(mix, FLOOR)).sum(axis=2).argmax(axis=1)


def _fit_ltd(c1: np.ndarray, c2: np.ndarray, c3: np.ndarray) -> np.ndarray:
    """Fit the three-copula mixture and return each stock's LTD."""
    stocks = c1.shape[0]
    rows = np.arange(stocks)
    i1 = np.full(stocks, THETA_START)
    w1 = np.full(stocks, 1.0 / 3.0)
    w2 = np.full(stocks, 1.0 / 3.0)
    w3 = np.full(stocks, 1.0 / 3.0)
    a = c1[rows, i1]
    b = c2[rows, np.full(stocks, RHO_START)]
    c = c3[rows, np.full(stocks, THETA_START)]

    for _ in range(OUTER_ITERATIONS):
        for _ in range(EM_STEPS):
            part1 = w1[:, None] * a
            part2 = w2[:, None] * b
            part3 = w3[:, None] * c
            mix = np.maximum(part1 + part2 + part3, FLOOR)
            w1 = (part1 / mix).mean(axis=1)
            w2 = (part2 / mix).mean(axis=1)
            w3 = (part3 / mix).mean(axis=1)

        i1 = _best_index(c1, w1, w2[:, None] * b + w3[:, None] * c)
        a = c1[rows, i1]
        i2 = _best_index(c2, w2, w1[:, None] * a + w3[:, None] * c)
        b = c2[rows, i2]
        i3 = _best_index(c3, w3, w1[:, None] * a + w2[:, None] * b)
        c = c3[rows, i3]

    return w1 * 2.0 ** (-1.0 / THETAS[i1])


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if MARKET not in prices.columns:
            return {}
        returns = (prices / prices.shift(1) - 1.0).iloc[1:].iloc[-WINDOW:]
        market = returns[MARKET]
        stocks = returns.drop(columns=MARKET)

        paired = stocks.notna().to_numpy() & market.notna().to_numpy()[:, None]
        counts = paired.sum(axis=0)
        eligible = counts >= MIN_PAIRS
        if int(eligible.sum()) < MIN_ELIGIBLE:
            return {}

        # Ranks within each stock's own paired days, shape (stocks, days).
        stock_ranks = stocks.where(paired).rank().to_numpy().T
        market_matrix = np.where(paired, market.to_numpy()[:, None], np.nan)
        market_ranks = pd.DataFrame(market_matrix).rank().to_numpy().T
        mask = paired.T

        ltd: dict[str, float] = {}
        for n in np.unique(counts[eligible]):
            size = int(n)
            quantiles = np.array(
                [_normal_quantile(j / (2.0 * (size + 1))) for j in range(1, 2 * size + 2)]
            )
            group = np.flatnonzero(counts == size)
            for start in range(0, len(group), BATCH):
                cols = group[start:start + BATCH]
                rank_u = stock_ranks[cols][mask[cols]].reshape(len(cols), size)
                rank_v = market_ranks[cols][mask[cols]].reshape(len(cols), size)
                u = rank_u / (size + 1)
                v = rank_v / (size + 1)
                x = quantiles[np.rint(2.0 * rank_u).astype(int) - 1]
                y = quantiles[np.rint(2.0 * rank_v).astype(int) - 1]
                values = _fit_ltd(_clayton(u, v), _gaussian(x, y), _clayton(1.0 - u, 1.0 - v))
                for col, value in zip(cols, values):
                    ltd[stocks.columns[col]] = float(value)

        ordered = sorted(ltd, key=lambda ticker: (ltd[ticker], ticker))
        k = len(ordered) // QUANTILE
        target = {ticker: -1.0 / k for ticker in ordered[:k]}
        target.update({ticker: 1.0 / k for ticker in ordered[-k:]})
        return target
