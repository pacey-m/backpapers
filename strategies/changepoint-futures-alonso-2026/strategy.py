"""Changepoint-filter timing on cross-asset futures.

Paper: Noguer Alonso, M. (2026), "When Does a Changepoint Filter Improve Factor
Forecasts?", Zenodo. doi:10.5281/zenodo.24958420

Rules (meta.json "rules"):
1. At each month-end, for each of the seven futures separately, take the last
   close of every calendar month in the available price history, including the
   current one, and compute simple monthly returns y between consecutive
   month-end closes. Only returns up to the decision date are used. A market
   with fewer than 24 monthly returns gets weight zero (our choice).
2. Run an exact, unpruned Bayesian online changepoint filter over these returns
   in time order with a constant hazard h = 1/24. The first observation starts
   with all probability on segment age zero. Before each later observation, and
   for the next-month forecast, the age-zero (new segment) weight is h times the
   total posterior probability, and each older age r >= 1 has weight p(r) times
   (1 - h). After observing a return, multiply each weight by that component's
   predictive density of it, normalise, and increase every age by one.
3. A component of age r uses only the last r returns (none for a new segment)
   with an intercept-only normal-inverse-gamma prior: m0 = 0, K0 = 4, a0 = 4,
   b0 = 0.0027. With S the sum and Q the sum of squares of those returns:
   K = 4 + r, m = S / K, a = 4 + r/2, b = 0.0027 + (Q - K*m*m) / 2. The same
   prior is used for every market.
4. The predictive density of a component is Student-t with 2a degrees of
   freedom, location m and squared scale b*(1 + 1/K)/a. Its predictive variance
   is v = b*(1 + 1/K)/(a - 1).
5. For the next month, with forecast weights q(r), compute the mixture mean
   mbar = sum of q(r)*m(r) and the mixture second moment
   M2 = sum of q(r)*(v(r) + m(r)^2).
6. With risk aversion gamma = 5 and cost parameter c = 0.001 (10 basis points),
   the target exposure is mbar / (gamma*M2) and the half-width of the inaction
   band is c / (gamma*M2).
7. Clip the previous month's exposure f into the interval
   [target - half-width, target + half-width], then clip the result into
   [-1, 1]. This is the new exposure f. The exposure path starts at zero at the
   first month of the available history (our choice) and is updated month by
   month, each month using only the returns known at that time.
8. The portfolio weight of each future is f / 7 (equal split across the seven
   markets, our choice), so gross exposure is at most 1. Weights are updated at
   each month-end.

Implementation notes
* The "available price history" is the window of `lookback` sessions, so the
  filter and the exposure path are restarted from it at every decision.
* Month-end closes are the last close of each calendar month in the window; the
  first, possibly partial, month still supplies its month-end close. On the
  engine's forced initial decision (not a month-end) the latest close stands in
  for the current month's close.
* A market with no price on the decision date gets weight 0; the others keep
  their 1/7 share.
* The cost parameter c only shapes the inaction band; actual trading costs are
  charged by the engine.
* The target weight f/7 is sent every month, even when f is unchanged.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HAZARD = 1.0 / 24.0
M0 = 0.0
K0 = 4.0
A0 = 4.0
B0 = 0.0027
GAMMA = 5.0
COST = 0.001
MIN_RETURNS = 24
MAX_EXPOSURE = 1.0
SLEEVES = 7


def _components(y: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Posterior (K, m, a, b) for segment ages 0..len(y), age r using the last r returns."""
    recent_first = y[::-1]
    total = np.concatenate(([0.0], np.cumsum(recent_first)))
    squares = np.concatenate(([0.0], np.cumsum(recent_first ** 2)))
    age = np.arange(len(y) + 1, dtype=float)
    k = K0 + age
    m = (K0 * M0 + total) / k
    a = A0 + age / 2.0
    b = B0 + (squares + K0 * M0 ** 2 - k * m ** 2) / 2.0
    return k, m, a, b


def _log_density(x: float, k: np.ndarray, m: np.ndarray, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Log Student-t predictive density of x under each component."""
    df = 2.0 * a
    scale2 = b * (1.0 + 1.0 / k) / a
    log_norm = np.array([math.lgamma((d + 1.0) / 2.0) - math.lgamma(d / 2.0) for d in df.tolist()])
    return (
        log_norm
        - 0.5 * np.log(df * math.pi * scale2)
        - (df + 1.0) / 2.0 * np.log1p((x - m) ** 2 / (df * scale2))
    )


def _exposure(y: np.ndarray) -> float:
    """Run the filter and the banded exposure path over y; return the latest exposure."""
    f = 0.0
    q = np.ones(1)  # the first observation: all probability on age zero
    k, m, a, b = _components(y[:0])
    for n in range(len(y)):
        log_pred = _log_density(float(y[n]), k, m, a, b)
        post = q * np.exp(log_pred - log_pred.max())
        post = post / post.sum()

        # Ages increase by one; a new segment gets the hazard weight.
        q = np.concatenate(([HAZARD], (1.0 - HAZARD) * post))
        k, m, a, b = _components(y[: n + 1])

        variance = b * (1.0 + 1.0 / k) / (a - 1.0)
        mean = float(np.sum(q * m))
        second_moment = float(np.sum(q * (variance + m ** 2)))
        target = mean / (GAMMA * second_moment)
        half_width = COST / (GAMMA * second_moment)

        f = min(max(f, target - half_width), target + half_width)
        f = min(max(f, -MAX_EXPOSURE), MAX_EXPOSURE)
    return f


class Strategy(BaseStrategy):
    universe = ["ES=F", "ZN=F", "CL=F", "GC=F", "ZC=F", "6E=F", "6J=F"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        latest = prices.iloc[-1]

        result: dict[str, float] = {}
        for ticker in self.universe:
            result[ticker] = 0.0
            if not np.isfinite(latest[ticker]):
                continue
            closes = month_end[ticker].dropna()
            returns = closes.pct_change().iloc[1:].to_numpy(dtype=float)
            returns = returns[np.isfinite(returns)]
            if len(returns) < MIN_RETURNS:
                continue
            result[ticker] = float(_exposure(returns)) / SLEEVES
        return result
