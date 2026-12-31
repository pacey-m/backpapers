"""Quantile-regression distribution timing of stocks and bonds.

Paper: Pedersen, T. Q. (2015), "Predictable Return Distributions", Journal of
Forecasting. doi:10.1002/for.2323

Rules (meta.json "rules"):
1. There are two separate portfolios, each with half of the capital (our choice
   of split): one chooses between stocks (SPY) and cash, the other between
   5-year-type Treasuries (IEI) and cash. Each applies the rules below to its
   own asset.
2. Decide on the last session of each month. The state variable x for a calendar
   month is stock variance: the sum of the squared daily simple returns of ^GSPC
   over all sessions of that month (the first return of a month is measured from
   the previous month's last close).
3. For each month m+1, the asset's excess return y is its simple return from the
   last adjusted close of month m to the last adjusted close of month m+1, minus
   the risk-free rate Rf known at the end of month m, taken as the ^IRX close
   divided by 100 and by 12 (our choice of T-bill series and conversion).
4. Re-estimate every month on all pairs (x of month m, y of month m+1) with
   complete months inside the available price history (about 30-35 pairs; the
   paper uses an expanding window from 1941). Trade only if there are at least 24
   pairs (our choice); otherwise hold no position.
5. For each of the 11 quantiles tau = 0.05, 0.10, 0.20, 0.30, 0.40, 0.50, 0.60,
   0.70, 0.80, 0.90 and 0.95, fit y = a + b*x by linear quantile regression
   (minimise the sum of the check losses (tau - 1[u<0])*u of the residuals u).
   The forecast quantile q(tau) is a + b*x, using x of the month that has just
   ended.
6. Treat the 11 forecasts as a discrete distribution of next month's excess
   return, with probability 0.05 on q(0.05), 0.10 on each of q(0.10) to q(0.90),
   and 0.05 on q(0.95).
7. The investor has power utility with relative risk aversion 1, that is, log
   utility. Choose the weight w from 0.00 to 1.00 in steps of 0.01 that
   maximises the probability-weighted sum of ln(1 + w*q(tau) + Rf), with Rf the
   current monthly rate. If several weights tie, take the smallest (our choice).
8. Target weights are 0.5*w_stock in SPY and 0.5*w_bond in IEI. No short
   positions and no borrowing; the rest stays in cash. ^GSPC and ^IRX always have
   weight 0.

Implementation notes
* Quantile regression with an intercept and one regressor has an optimal line
  through two observations. Every line through two observations with distinct x
  is tried, plus every flat line through one observation. Among losses tied
  within 1e-12 the first candidate (in chronological order, sloped lines first)
  is kept. Crossing quantiles are used as they are.
* The first calendar month of the window may be partial and has no prior close,
  so it only supplies the base close and rate for the following month.
* On a decision date that is not a month-end (the engine's forced first
  decision), the unfinished month is left out: x is that of the last completed
  month. The current Rf is always the latest ^IRX close.
* A weight w with 1 + w*q + Rf <= 0 for any quantile is not allowed.
* ^GSPC and ^IRX gaps are forward-filled.
* lookback = 740 sessions (about 35 months) fits inside the warm-up history
  before 2018.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ASSETS = ["SPY", "IEI"]
SLEEVE = 0.5
MIN_PAIRS = 24
TAUS = [0.05, 0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90, 0.95]
PROBS = np.array([0.05] + [0.10] * 9 + [0.05])
GRID = np.arange(101) / 100.0
TOL = 1e-12


def _quantile_forecasts(x: np.ndarray, y: np.ndarray, x_last: float) -> np.ndarray:
    """Forecast quantiles of y at x_last from exact linear quantile regressions."""
    i, j = np.triu_indices(len(x), k=1)
    distinct = x[i] != x[j]
    i, j = i[distinct], j[distinct]
    slope = (y[j] - y[i]) / (x[j] - x[i])
    intercept = y[i] - slope * x[i]
    b = np.concatenate([slope, np.zeros(len(x))])
    a = np.concatenate([intercept, y])
    resid = y[None, :] - a[:, None] - b[:, None] * x[None, :]

    forecasts = []
    for tau in TAUS:
        loss = ((tau - (resid < 0.0)) * resid).sum(axis=1)
        best = int(np.flatnonzero(loss <= loss.min() + TOL)[0])
        forecasts.append(a[best] + b[best] * x_last)
    return np.array(forecasts)


def _log_utility_weight(q: np.ndarray, rf: float) -> float:
    """Grid weight with the highest expected log utility (smallest on ties)."""
    wealth = 1.0 + GRID[:, None] * q[None, :] + rf
    allowed = (wealth > 0.0).all(axis=1)
    if not allowed.any():
        return 0.0
    utility = np.full(len(GRID), -np.inf)
    utility[allowed] = np.log(wealth[allowed]) @ PROBS
    return float(GRID[np.flatnonzero(utility >= utility.max() - TOL)[0]])


class Strategy(BaseStrategy):
    universe = ["SPY", "IEI", "^GSPC", "^IRX"]
    rebalance = "M"
    lookback = 740

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}

        months = prices.index.to_period("M")
        gspc = prices["^GSPC"].ffill()
        irx = prices["^IRX"].ffill()
        daily = gspc / gspc.shift(1) - 1.0

        variance = (daily ** 2).groupby(months).sum(min_count=1)
        close = prices[ASSETS].groupby(months).last()
        rate = irx.groupby(months).last() / 100.0 / 12.0
        if not ctx.is_month_end:
            variance, close, rate = variance.iloc[:-1], close.iloc[:-1], rate.iloc[:-1]

        # Pairs need at least the partial first month, one x month and one y month.
        if len(variance) < MIN_PAIRS + 2:
            return target

        excess = (close / close.shift(1) - 1.0).sub(rate.shift(1), axis=0)
        x_all = variance.to_numpy(dtype=float)
        x = x_all[1:-1]
        x_last = float(x_all[-1])
        rf = float(irx.iloc[-1]) / 100.0 / 12.0
        if not (np.isfinite(x_last) and np.isfinite(rf)):
            return target

        for asset in ASSETS:
            y = excess[asset].to_numpy(dtype=float)[2:]
            valid = np.isfinite(x) & np.isfinite(y)
            if int(valid.sum()) < MIN_PAIRS:
                continue
            q = _quantile_forecasts(x[valid], y[valid], x_last)
            target[asset] = SLEEVE * _log_utility_weight(q, rf)
        return target
