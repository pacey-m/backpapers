"""Momentum winners against a beta-matched benchmark of other momentum deciles.

Paper: Noguer Alonso, M. (2026), "Low Risk, Momentum and the Choice of
Benchmark", Zenodo. doi:10.5281/zenodo.25396173

Rules (meta.json "rules"):
1. At the last session of each month, take the S&P 500 members on that date and
   their month-end adjusted closes. SPY is not part of the ranking.
2. Momentum signal for the coming month t: cumulative return over months t-12
   through t-2. With m the month just ended, this is close(end of month m-1) /
   close(end of month m-12) - 1, so the latest month is skipped. A stock needs
   closes at month-ends m-12, m-1 and m to be ranked.
3. Sort the ranked stocks by the signal into ten groups of as near equal size as
   possible (our choice, in place of NYSE breakpoints). Decile 1 holds the past
   losers and decile 10 the past winners. Stocks are equal-weighted within each
   decile (our choice, in place of value weights).
4. Rebuild each decile's past return series inside the history window. At every
   earlier month-end with enough history, form the ten deciles by the same
   signal from the stocks now in the universe. Each decile's daily return over
   the following month is the equal-weighted mean of its members' daily returns.
   The series runs up to and including the decision date.
5. For each decile, estimate the market beta b_i as the slope of an OLS
   regression, with intercept, of its daily returns on SPY daily returns, using
   all the days of the rebuilt series (our choice, in place of 120 monthly excess
   returns). If fewer than 200 daily observations exist, hold no positions.
6. Target beta: b* = min(max of b_1..b_9, max(min of b_1..b_9, b_10)). This is
   the winner decile's beta clipped to the range of the other nine deciles, with
   the loser decile 1 included. Every month is kept, including those where the
   clip applies.
7. Benchmark weights on deciles 1-9: list every vertex portfolio. A vertex is
   either a single decile with b_i = b*, or a pair with b_i < b* < b_j weighted
   w_i = (b_j - b*) / (b_j - b_i) and w_j = 1 - w_i. The benchmark is the
   equal-weighted average of all these distinct vertices.
8. Hold +100% of NAV in decile 10, split equally among its stocks, and -100% of
   NAV in the benchmark: each stock in decile d (1-9) gets -(benchmark weight of
   d) / (number of stocks in d). SPY has weight 0. Hold until the next
   month-end. There is no volatility scaling, stop or market filter.

Implementation notes
* A month-end is the last row of each calendar month in the window, and its close
  is the close on that row (no filling). The decision date is month-end m. On the
  engine's forced initial decision, which is not a month-end, the latest close
  stands in for it.
* Earlier formation months are all those in the window with 12 prior month-ends.
  Membership formed at month-end s applies to the sessions after s up to and
  including the next month-end.
* Missing daily returns are left out of a decile's mean, without filling across
  gaps. The 200-observation minimum counts days on which SPY and all ten decile
  returns are finite.
* Signal ties are broken by column order (stable sort). Fewer than 10 rankable
  stocks: that formation month is skipped (at the decision date, hold nothing).
* Betas equal to b* are matched with a tolerance of 1e-12.
* All weights are multiplied by 0.9999 so that floating-point rounding cannot
  push gross exposure above 2.
* lookback = 500 sessions, about the most the index price history allows.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
N_DECILES = 10
FORMATION_MONTHS = 12
MIN_OBS = 200
BETA_TOL = 1e-12
WEIGHT_SCALE = 0.9999


def _deciles(monthly: np.ndarray, s: int, stocks: np.ndarray) -> list[np.ndarray] | None:
    """Column positions of the ten momentum deciles formed at month-end s."""
    start = monthly[s - FORMATION_MONTHS, stocks]
    end = monthly[s - 1, stocks]
    now = monthly[s, stocks]
    ok = np.isfinite(start) & np.isfinite(end) & np.isfinite(now)
    ranked = stocks[ok]
    if ranked.size < N_DECILES:
        return None
    signal = end[ok] / start[ok] - 1.0
    order = np.argsort(signal, kind="stable")
    return np.array_split(ranked[order], N_DECILES)


def _row_mean(block: np.ndarray) -> np.ndarray:
    """Equal-weighted mean of each row over its finite values (NaN if none)."""
    finite = np.isfinite(block)
    count = finite.sum(axis=1)
    total = np.where(finite, block, 0.0).sum(axis=1)
    return np.where(count > 0, total / np.maximum(count, 1), np.nan)


def _benchmark_weights(betas: np.ndarray, target: float) -> np.ndarray:
    """Equal-weighted average of all vertex portfolios with beta equal to target."""
    n = betas.size
    vertices: list[np.ndarray] = []
    for i in range(n):
        if abs(betas[i] - target) <= BETA_TOL:
            vertex = np.zeros(n)
            vertex[i] = 1.0
            vertices.append(vertex)
    for i in range(n):
        if not betas[i] < target - BETA_TOL:
            continue
        for j in range(n):
            if betas[j] > target + BETA_TOL:
                vertex = np.zeros(n)
                vertex[i] = (betas[j] - target) / (betas[j] - betas[i])
                vertex[j] = 1.0 - vertex[i]
                vertices.append(vertex)
    return np.mean(vertices, axis=0)


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if MARKET not in prices.columns:
            return {}
        values = prices.to_numpy(dtype=float)
        stocks = np.flatnonzero(np.asarray(prices.columns != MARKET))
        market = prices.columns.get_loc(MARKET)

        month_key = np.asarray(prices.index.year) * 12 + np.asarray(prices.index.month)
        month_ends = np.flatnonzero(np.append(np.diff(month_key) != 0, True))
        monthly = values[month_ends]
        current = len(month_ends) - 1
        if current <= FORMATION_MONTHS:
            return {}

        daily = np.full(values.shape, np.nan)
        daily[1:] = values[1:] / values[:-1] - 1.0

        decile_blocks: list[np.ndarray] = []
        market_blocks: list[np.ndarray] = []
        for s in range(FORMATION_MONTHS, current):
            groups = _deciles(monthly, s, stocks)
            if groups is None:
                continue
            block = daily[month_ends[s] + 1 : month_ends[s + 1] + 1]
            decile_blocks.append(np.column_stack([_row_mean(block[:, g]) for g in groups]))
            market_blocks.append(block[:, market])
        if not decile_blocks:
            return {}

        returns = np.vstack(decile_blocks)
        market_returns = np.concatenate(market_blocks)
        valid = np.isfinite(market_returns) & np.isfinite(returns).all(axis=1)
        if int(valid.sum()) < MIN_OBS:
            return {}

        x = market_returns[valid] - market_returns[valid].mean()
        y = returns[valid] - returns[valid].mean(axis=0)
        variance = float(x @ x)
        if variance <= 0.0:
            return {}
        betas = (x @ y) / variance

        others = betas[:-1]
        target = float(min(others.max(), max(others.min(), betas[-1])))
        benchmark = _benchmark_weights(others, target)

        groups = _deciles(monthly, current, stocks)
        if groups is None:
            return {}

        names = prices.columns
        result: dict[str, float] = {}
        winners = groups[-1]
        for i in winners:
            result[names[i]] = float(WEIGHT_SCALE / winners.size)
        for group, weight in zip(groups[:-1], benchmark):
            if weight > 0.0:
                for i in group:
                    result[names[i]] = float(-WEIGHT_SCALE * weight / group.size)
        return result
