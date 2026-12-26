"""Annual shrinkage maximum-Sharpe portfolio across ten futures markets.

Paper: Shetty, S. (2026), "Mean -Variance Optimization of NSE Large Cap
Portfolios-A Seven Cycle Out -of-Sample Test against Nifty 50 TRI (2019-2026)".
doi:10.2139/ssrn.7682542 (the construction is applied here to CME futures).

Rules (meta.json "rules"):
1. The universe is ten futures: ES=F, NQ=F, ZN=F, ZB=F, GC=F, CL=F, HG=F, ZC=F,
   6E=F and 6J=F. The strategy is called at each month-end.
2. New weights are formed only at the last session of March each year. On every
   other month-end the strategy returns 'no change', so positions drift with
   prices and are not rebalanced.
3. Exception for the start: if no position is held yet, form weights at the
   first decision date, using only data up to and including the most recent
   end-of-March session.
4. Estimation window: the daily simple returns of the ten futures over all
   sessions available up to the formation date, at most the last 690 returns
   (about 2.75 years). Use only sessions on which all ten have a return. If
   fewer than 500 such returns exist, hold nothing.
5. Expected returns: take each future's mean daily return over the window and
   shrink it halfway towards the average of the ten means
   (mu_i = 0.5 * own mean + 0.5 * cross-sectional mean).
6. Covariance: the Ledoit-Wolf (2004) shrinkage estimator of the daily return
   covariance matrix, with a scaled identity matrix (average variance on the
   diagonal) as the target and the shrinkage intensity computed from the same
   window.
7. Weights: maximise the Sharpe ratio w'mu / sqrt(w' Sigma w), with a zero
   risk-free rate, subject to weights summing to 1 and each weight between 0.01
   and 0.25.
8. If no portfolio within these bounds has a positive expected return, use the
   minimum-variance portfolio under the same bounds instead.
9. Weights are notional exposure as a fraction of NAV (total 100%, all long, no
   leverage). The portfolio is always invested once started.

Implementation notes
* lookback = 700 sessions, enough for the 690 returns at a March formation. At a
  start between formation dates the history is cut at the last session of the
  most recent March, so that window is shorter (it must still hold 500 returns).
* A March formation is the month-end call in March. Any other call with no
  position held (including one earlier in March) uses the previous end of March.
* The optimiser is a deterministic projected gradient ascent with a backtracking
  step. The Sharpe ratio is quasi-concave where the expected return is positive,
  so starting from a feasible portfolio with a positive expected return reaches
  the global maximum. Means and covariances are annualised to help the step
  size; this does not change the solution.
"""
from __future__ import annotations

from typing import Callable

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["ES=F", "NQ=F", "ZN=F", "ZB=F", "GC=F", "CL=F", "HG=F", "ZC=F", "6E=F", "6J=F"]
FORMATION_MONTH = 3
MAX_RETURNS = 690
MIN_RETURNS = 500
MEAN_SHRINK = 0.5
MIN_WEIGHT = 0.01
MAX_WEIGHT = 0.25
SESSIONS_PER_YEAR = 252.0
MAX_ITERATIONS = 10000
TOLERANCE = 1e-10


def _ledoit_wolf(returns: np.ndarray) -> np.ndarray:
    """Ledoit-Wolf (2004) shrinkage towards a scaled identity (T x N input)."""
    x = returns - returns.mean(axis=0)
    n_obs, n_assets = x.shape
    sample = x.T @ x / n_obs
    target = np.eye(n_assets) * (np.trace(sample) / n_assets)
    d2 = float(((sample - target) ** 2).sum())
    if d2 <= 0.0:
        return sample
    outer = x[:, :, None] * x[:, None, :]
    b2 = min(d2, float(((outer - sample) ** 2).sum()) / n_obs ** 2)
    intensity = b2 / d2
    return intensity * target + (1.0 - intensity) * sample


def _project(v: np.ndarray) -> np.ndarray:
    """Euclidean projection onto {sum w = 1, MIN_WEIGHT <= w <= MAX_WEIGHT}.

    The solution is clip(v - tau, MIN, MAX). Its sum is piecewise linear in tau,
    so tau is found exactly by interpolating between the breakpoints.
    """
    points = np.sort(np.concatenate([v - MAX_WEIGHT, v - MIN_WEIGHT]))
    totals = np.clip(v[None, :] - points[:, None], MIN_WEIGHT, MAX_WEIGHT).sum(axis=1)
    tau = np.interp(1.0, totals[::-1], points[::-1])
    return np.clip(v - tau, MIN_WEIGHT, MAX_WEIGHT)


def _ascend(
    start: np.ndarray,
    objective: Callable[[np.ndarray], float],
    gradient: Callable[[np.ndarray], np.ndarray],
) -> np.ndarray:
    """Maximise ``objective`` over the bounded simplex by projected gradient ascent."""
    w = start
    value = objective(w)
    step = 1.0
    for _ in range(MAX_ITERATIONS):
        grad = gradient(w)
        candidate = _project(w + step * grad)
        move = candidate - w
        if float(np.abs(move).max()) <= TOLERANCE:
            break
        new_value = objective(candidate)
        if new_value >= value + float(grad @ move) - float(move @ move) / (2.0 * step):
            w, value = candidate, new_value
            step *= 2.0
        else:
            step *= 0.5
    return w


def _highest_return_portfolio(mu: np.ndarray) -> np.ndarray:
    """Feasible portfolio with the highest expected return."""
    w = np.full(len(mu), MIN_WEIGHT)
    remaining = 1.0 - float(w.sum())
    for i in np.argsort(-mu, kind="stable"):
        extra = min(MAX_WEIGHT - MIN_WEIGHT, remaining)
        w[i] += extra
        remaining -= extra
    return w


def _optimise(mu: np.ndarray, cov: np.ndarray) -> np.ndarray:
    """Maximum-Sharpe weights, or minimum variance if no return can be positive."""
    equal = np.full(len(mu), 1.0 / len(mu))
    best = _highest_return_portfolio(mu)

    if float(mu @ best) <= 0.0:
        return _ascend(
            equal,
            lambda w: -float(w @ cov @ w),
            lambda w: -2.0 * (cov @ w),
        )

    def sharpe(w: np.ndarray) -> float:
        return float(mu @ w) / float(np.sqrt(w @ cov @ w))

    def sharpe_gradient(w: np.ndarray) -> np.ndarray:
        cov_w = cov @ w
        vol = float(np.sqrt(w @ cov_w))
        return mu / vol - float(mu @ w) * cov_w / vol ** 3

    start = equal if float(mu @ equal) > 0.0 else best
    return _ascend(start, sharpe, sharpe_gradient)


class Strategy(BaseStrategy):
    universe = list(TICKERS)
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        formation_day = ctx.is_month_end and ctx.date.month == FORMATION_MONTH
        if formation_day:
            history = prices
        elif ctx.holdings:
            return None
        else:
            # Start-up: use data only up to the most recent end of March.
            year = ctx.date.year if ctx.date.month > FORMATION_MONTH else ctx.date.year - 1
            index = prices.index
            history = prices.loc[
                (index.year < year) | ((index.year == year) & (index.month <= FORMATION_MONTH))
            ]

        closes = history[TICKERS]
        returns = (closes / closes.shift(1) - 1.0).replace([np.inf, -np.inf], np.nan)
        returns = returns.dropna(how="any").iloc[-MAX_RETURNS:]
        if len(returns) < MIN_RETURNS:
            return {}

        values = returns.to_numpy(dtype=float)
        means = values.mean(axis=0)
        mu = (1.0 - MEAN_SHRINK) * means + MEAN_SHRINK * means.mean()
        cov = _ledoit_wolf(values)

        w = _optimise(mu * SESSIONS_PER_YEAR, cov * SESSIONS_PER_YEAR)
        return {ticker: float(weight) for ticker, weight in zip(TICKERS, w)}
