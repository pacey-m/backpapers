"""Changepoint-filter timing of the size spread (IWM minus IWB).

Paper: Miquel Noguer Alonso (2026), "When Does a Changepoint Filter Improve
Factor Forecasts?", Zenodo. doi:10.5281/zenodo.24958420

Rules (meta.json "rules"):
1. The traded series is the size spread: each month's return of IWM minus the
   same month's return of IWB (our choice of proxy for SMB), as a decimal. The
   same filter, prior, hazard and exposure rule that the paper uses for its
   factors are applied to it unchanged.
2. At the last session of each month, compute monthly returns from month-end
   adjusted closes, using every complete month in the available price history,
   including the month just ended. These observations y_1..y_n, in time order,
   forecast next month's spread return.
3. Each candidate regime of age r uses a conjugate normal inverse-gamma model
   with only an intercept, fitted to the last r observations, with m0 = 0,
   K0 = 4, a0 = 4, b0 = 0.0027. K = 4 + r; m = (sum of y)/K; a = 4 + r/2;
   b = 0.0027 + (sum of y^2 - K*m^2)/2. Age r = 0 is the prior alone.
4. The predictive density of the next observation for age r is a Student t with
   2a degrees of freedom, location m and squared scale b*(1 + 1/K)/a. Its
   variance is v = b*(1 + 1/K)/(a - 1).
5. Run the exact, unpruned online changepoint filter with a constant hazard
   h = 1/24 (expected regime length 24 months). Before the first observation all
   mass is on age 0. Before each later observation, the predictive weight is
   q(0) = h and q(r) = p(r)*(1 - h) for r >= 1, where p is the posterior over
   ages after the previous observation. After observing y, multiply each q(r) by
   the age-r predictive density of y, normalise, and increase every age by one.
6. For the forecast of next month, form the weights q from the posterior after
   y_n, then compute the mixture mean mbar = sum of q(r)*m(r) and the second
   moment M2 = sum of q(r)*(v(r) + m(r)^2).
7. The frictionless target exposure is f* = mbar/(gamma*M2) with gamma = 5. The
   no-trade half-width is c/(gamma*M2) with c = 0.001 (10 basis points per unit
   change in exposure).
8. The new exposure f is the previous exposure clipped into the interval
   [f* - c/(gamma*M2), f* + c/(gamma*M2)], and then clipped into [-1, 1].
9. The exposure path starts at zero and decisions are made from the start of the
   available history (warm-up included): at each rebalance, rebuild it month by
   month over the available observations, each month using only data up to that
   month, and take the latest value.
10. Hold weight +f in IWM and -f in IWB until the next month-end (equal dollar
    legs, our choice). Any remaining capital is idle cash.

Implementation notes
* A month-end close is the last close of each calendar month in the window. The
  first month in the window only serves as the base for the second month's
  return.
* The "available price history" is the window passed by the engine
  (lookback = 700 sessions), so the filter and exposure path are rebuilt from
  that window at each rebalance.
* The engine's forced initial decision is not a month-end; the unfinished month
  is then dropped, since only complete months are observations.
* The path starts at f = 0 before the forecast that follows y_1.
* The filter weights are normalised in log space.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SMALL = "IWM"
LARGE = "IWB"
M0_PRECISION = 4.0  # K0 (prior mean m0 = 0)
A0 = 4.0
B0 = 0.0027
HAZARD = 1.0 / 24.0
GAMMA = 5.0
BAND_COST = 0.001
MAX_EXPOSURE = 1.0


def _components(history: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Posterior (m, K, a, b) for every regime age r = 0..len(history)."""
    recent = history[::-1]
    sums = np.concatenate(([0.0], np.cumsum(recent)))
    squares = np.concatenate(([0.0], np.cumsum(recent ** 2)))
    ages = np.arange(len(history) + 1, dtype=float)
    k = M0_PRECISION + ages
    m = sums / k
    a = A0 + ages / 2.0
    b = B0 + (squares - k * m ** 2) / 2.0
    return m, k, a, b


def _log_student_t(y: float, m: np.ndarray, k: np.ndarray, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Log predictive density of y under each regime age."""
    nu = 2.0 * a
    scale_sq = b * (1.0 + 1.0 / k) / a
    log_norm = np.array([math.lgamma((n + 1.0) / 2.0) - math.lgamma(n / 2.0) for n in nu.tolist()])
    return (
        log_norm
        - 0.5 * np.log(nu * math.pi * scale_sq)
        - (nu + 1.0) / 2.0 * np.log1p((y - m) ** 2 / (nu * scale_sq))
    )


def _exposure(y: np.ndarray) -> float:
    """Run the filter over y and return the latest exposure of the banded path."""
    exposure = 0.0
    q = np.array([1.0])  # before the first observation all mass is on age 0
    for t in range(len(y)):
        # Update with observation y[t], using the data before it.
        m, k, a, b = _components(y[:t])
        log_post = np.log(q) + _log_student_t(float(y[t]), m, k, a, b)
        post = np.exp(log_post - log_post.max())
        post = post / post.sum()

        # Every age grows by one; these are the weights for the next month.
        q = np.concatenate(([HAZARD], (1.0 - HAZARD) * post))

        # Forecast next month with the data up to and including y[t].
        m, k, a, b = _components(y[: t + 1])
        v = b * (1.0 + 1.0 / k) / (a - 1.0)
        mean = float(np.dot(q, m))
        second_moment = float(np.dot(q, v + m ** 2))

        target = mean / (GAMMA * second_moment)
        half_width = BAND_COST / (GAMMA * second_moment)
        exposure = min(max(exposure, target - half_width), target + half_width)
        exposure = min(max(exposure, -MAX_EXPOSURE), MAX_EXPOSURE)
    return float(exposure)


class Strategy(BaseStrategy):
    universe = ["IWM", "IWB"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if not ctx.is_month_end:
            month_end = month_end.iloc[:-1]
        returns = month_end.pct_change().iloc[1:]
        spread = (returns[SMALL] - returns[LARGE]).dropna()
        f = _exposure(spread.to_numpy(dtype=float))
        return {SMALL: f, LARGE: -f}
