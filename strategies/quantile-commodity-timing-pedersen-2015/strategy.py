"""Quantile-forecast timing of commodity futures with realised variance.

Paper: Pedersen, T. Q. (2015), "Predictable Return Distributions", Journal of
Forecasting. doi:10.1002/for.2323

Rules (meta.json "rules"):
1. Each of the eight futures is treated on its own as the single risky asset,
   next to cash. At each month-end its position is chosen by the steps below,
   using only that market's prices.
2. Build monthly series from daily closes of the front contract. The return y of
   a month is the month-end close divided by the previous month-end close, minus
   1. A futures return is already an excess return. The state variable x of a
   month is the sum of the squared daily simple returns of all sessions in that
   month.
3. Estimate recursively on all pairs (x of month t, y of month t+1) from
   complete months in the available price history, up to and including the
   current month (the history cap of about 700 sessions gives about 32 pairs;
   our choice). If there are fewer than 24 pairs, hold no position in that
   market (our choice).
4. For each of the 11 quantile levels 0.05, 0.10, 0.20, 0.30, 0.40, 0.50, 0.60,
   0.70, 0.80, 0.90 and 0.95, fit a linear quantile regression
   y(t+1) = a + b * x(t) by minimising the sum of check losses. The check loss of
   a residual e at level tau is (tau - 1 if e < 0, else tau) * e. The forecast
   quantile for next month is a + b * x of the current month. Use the forecasts
   as they come, without sorting crossed quantiles (our choice).
5. Attach probabilities to the forecasts: 0.05 to the 0.05-quantile, 0.10 to
   each of the nine quantiles from 0.10 to 0.90, and 0.05 to the 0.95-quantile.
6. Choose the weight w from the grid 0, 0.01, ..., 1 that maximises the sum of
   probability * ln(1 + w * forecast quantile). This is power utility with
   relative risk aversion 1, with the cash return set to zero. No short
   positions and no leverage. A weight for which any 1 + w * quantile is not
   positive is not allowed, and ties go to the smaller weight (our choice).
7. The target weight of each future is w divided by 8, so each market has an
   equal share of capital (our choice). The rest is uninvested. Positions are
   held until the next month-end.

Implementation notes
* lookback = 700 sessions. A month-end is the last session of a calendar month
  in the window. The first month of a market's data in the window may be partial
  and has no previous month-end, so it gives neither x nor y.
* NaN daily prices are skipped when computing returns. A calendar month with no
  prices stays missing, so no return spans it.
* The engine's one forced initial decision is not a month-end. There the
  unfinished month is left out of the estimation pairs, and its month-to-date x
  is used as the current x.
* With one regressor and a constant, an optimal quantile regression line passes
  through two observations. All such lines are tried (i < j, x[i] != x[j]) and
  the first one with the lowest loss (up to rounding) is kept. If all x are
  equal, b = 0 and a is the empirical quantile of y.
* A market without a valid current x or with fewer than 24 pairs gets weight 0.
  The divisor stays 8 in every case.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKETS = ["CL=F", "NG=F", "GC=F", "HG=F", "ZC=F", "ZS=F", "ZW=F", "LE=F"]
MIN_PAIRS = 24
TAUS = [0.05, 0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90, 0.95]
PROBS = np.array([0.05, 0.10, 0.10, 0.10, 0.10, 0.10, 0.10, 0.10, 0.10, 0.10, 0.05])
GRID = np.arange(101) / 100.0
LOSS_TOL = 1e-12


def monthly_series(closes: pd.Series, current: pd.Period) -> tuple[np.ndarray, np.ndarray]:
    """Monthly x (sum of squared daily returns) and y (return), first month dropped."""
    clean = closes.dropna()
    if clean.empty:
        return np.array([]), np.array([])
    daily = clean.pct_change()
    months = clean.index.to_period("M")
    month_close = clean.groupby(months).last()
    variance = (daily ** 2).groupby(months).sum(min_count=1)
    calendar = pd.period_range(month_close.index[0], current, freq="M")
    month_close = month_close.reindex(calendar)
    variance = variance.reindex(calendar)
    returns = month_close / month_close.shift(1) - 1.0
    return variance.to_numpy(dtype=float)[1:], returns.to_numpy(dtype=float)[1:]


def forecast_quantiles(x: np.ndarray, y: np.ndarray, x_now: float) -> np.ndarray:
    """Forecast quantile of next month's return at each level in TAUS."""
    first, second = np.triu_indices(len(x), k=1)
    distinct = x[first] != x[second]
    first, second = first[distinct], second[distinct]
    if len(first) == 0:
        return np.array([float(np.quantile(y, tau, method="inverted_cdf")) for tau in TAUS])

    slope = (y[second] - y[first]) / (x[second] - x[first])
    const = y[first] - slope * x[first]
    errors = y[None, :] - const[:, None] - slope[:, None] * x[None, :]

    forecasts = []
    for tau in TAUS:
        loss = (np.where(errors < 0.0, tau - 1.0, tau) * errors).sum(axis=1)
        best = int(np.flatnonzero(loss <= loss.min() + LOSS_TOL)[0])
        forecasts.append(float(const[best] + slope[best] * x_now))
    return np.array(forecasts)


def best_weight(quantiles: np.ndarray) -> float:
    """Grid weight with the highest expected log utility (smallest on ties)."""
    wealth = 1.0 + GRID[:, None] * quantiles[None, :]
    allowed = (wealth > 0.0).all(axis=1)
    utility = (np.log(np.where(wealth > 0.0, wealth, 1.0)) * PROBS).sum(axis=1)
    utility = np.where(allowed, utility, -np.inf)
    return float(GRID[int(np.argmax(utility))])


class Strategy(BaseStrategy):
    universe = ["CL=F", "NG=F", "GC=F", "HG=F", "ZC=F", "ZS=F", "ZW=F", "LE=F"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        current = prices.index[-1].to_period("M")
        targets: dict[str, float] = {}
        for ticker in MARKETS:
            targets[ticker] = 0.0
            x, y = monthly_series(prices[ticker], current)
            if len(x) == 0 or not math.isfinite(x[-1]):
                continue

            x_lag, y_next = x[:-1], y[1:]
            if not ctx.is_month_end:
                x_lag, y_next = x_lag[:-1], y_next[:-1]
            valid = np.isfinite(x_lag) & np.isfinite(y_next)
            if int(valid.sum()) < MIN_PAIRS:
                continue

            quantiles = forecast_quantiles(x_lag[valid], y_next[valid], float(x[-1]))
            if not np.isfinite(quantiles).all():
                continue
            targets[ticker] = best_weight(quantiles) / len(MARKETS)
        return targets
