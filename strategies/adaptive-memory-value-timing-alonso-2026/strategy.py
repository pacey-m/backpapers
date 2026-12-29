"""Changepoint-filter timing of the value factor.

Paper: Miquel Noguer Alonso (2026), "When Does a Changepoint Filter Improve
Factor Forecasts?", Zenodo. doi:10.5281/zenodo.24958420

Rules (meta.json "rules"):
1. At each month-end, take the month-end adjusted closes of IWD, IWN, IWF and
   IWO in the available history. For each month compute the value-minus-growth
   return y = 0.5*(r_IWD + r_IWN) - 0.5*(r_IWF + r_IWO), using simple monthly
   returns in decimals (ETF proxy for HML, our choice). Use every monthly return
   available in the window, oldest first.
2. Run a Bayesian online changepoint filter over the y series with constant
   hazard h = 1/24. The first observation has all mass on segment age 0. Before
   each later observation, age 0 (a new segment) gets weight h and each existing
   age r >= 1 gets p(r)*(1-h), where p(r) is the posterior after the previous
   month. After observing y, multiply each weight by that component's predictive
   density, normalise, and increase every age by one.
3. A component of age r is a conjugate Normal / inverse-gamma model of the mean
   fitted to the last r observations (age 0 is the prior alone), with m0 = 0,
   K0 = 4, a0 = 4, b0 = 0.0027. With n = r, S = sum of y and Q = sum of y^2:
   K = 4 + n, m = S/K, a = 4 + n/2, b = 0.0027 + (Q - K*m^2)/2. Its predictive
   is Student-t with 2a degrees of freedom, location m and squared scale
   b*(1 + 1/K)/a. Its predictive variance is v = b*(1 + 1/K)/(a - 1).
4. To forecast the next month after observing month t, form weights q(0) = h and
   q(r) = p_t(r)*(1-h) for r >= 1. Compute the mixture mean
   mbar = sum of q(r)*m_r and the second moment M2 = sum of q(r)*(v_r + m_r^2).
5. With risk aversion gamma = 5 and decision cost c = 0.001 (10 basis points),
   the frictionless target is mbar/(gamma*M2), and the no-trade band around it
   has half-width c/(gamma*M2).
6. The new exposure f is the previous month's exposure clipped into
   [target - half-width, target + half-width], then clipped into [-1, 1].
7. Rebuild the exposure path at every decision by running the forecast and
   clipping steps month by month through the whole window, starting from f = 0
   before the first return (our choice). The last value is the current exposure
   f. Each forecast uses only returns up to its own decision month.
8. Target weights are IWD = +0.5*f, IWN = +0.5*f, IWF = -0.5*f and
   IWO = -0.5*f. A positive f is long value and short growth, and a negative f
   is the reverse. Gross exposure is 2*|f|, at most 2. Rebalance monthly; the
   rest of the capital is uninvested cash.

Implementation notes
* A month-end close is the last row of each calendar month in the window. The
  first return runs from the first month-end to the second, so it is never
  partial.
* On a decision date that is not a month-end (the engine's forced initial
  decision), the unfinished month is dropped, so only month-end closes are used.
* With fewer than 12 monthly returns all weights are zero (our choice).
* lookback = 700 sessions, roughly 32 monthly returns.
* Predictive densities are computed in logs and normalised after subtracting
  the maximum.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HAZARD = 1.0 / 24.0
PRIOR_K = 4.0
PRIOR_A = 4.0
PRIOR_B = 0.0027
GAMMA = 5.0
DECISION_COST = 0.001
MAX_EXPOSURE = 1.0
MIN_RETURNS = 12
LEG = 0.5


def _components(history: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Posterior (K, m, a, b) for segment ages 0..len(history).

    Age r is fitted to the last r observations of ``history``.
    """
    recent_first = history[::-1]
    n = np.arange(len(history) + 1, dtype=float)
    total = np.concatenate(([0.0], np.cumsum(recent_first)))
    squares = np.concatenate(([0.0], np.cumsum(recent_first ** 2)))
    k = PRIOR_K + n
    m = total / k
    a = PRIOR_A + n / 2.0
    b = PRIOR_B + (squares - k * m ** 2) / 2.0
    return k, m, a, b


def _log_predictive(y: float, k: np.ndarray, m: np.ndarray, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Student-t log predictive density of ``y`` under each component."""
    nu = 2.0 * a
    s2 = b * (1.0 + 1.0 / k) / a
    log_gamma_ratio = np.array([math.lgamma((v + 1.0) / 2.0) - math.lgamma(v / 2.0) for v in nu])
    return (
        log_gamma_ratio
        - 0.5 * np.log(nu * math.pi * s2)
        - (nu + 1.0) / 2.0 * np.log1p((y - m) ** 2 / (nu * s2))
    )


def _exposure(returns: np.ndarray) -> float:
    """Run the filter and the no-trade band through all returns, from f = 0."""
    exposure = 0.0
    q = np.array([1.0])  # prior weights on ages for the next observation
    for j in range(len(returns)):
        k, m, a, b = _components(returns[:j])
        log_post = np.log(q) + _log_predictive(float(returns[j]), k, m, a, b)
        post = np.exp(log_post - log_post.max())
        post = post / post.sum()  # indexed by ages 1..j+1

        q = np.concatenate(([HAZARD], post * (1.0 - HAZARD)))
        k, m, a, b = _components(returns[: j + 1])
        variance = b * (1.0 + 1.0 / k) / (a - 1.0)
        mean = float(np.sum(q * m))
        second_moment = float(np.sum(q * (variance + m ** 2)))

        target = mean / (GAMMA * second_moment)
        half_width = DECISION_COST / (GAMMA * second_moment)
        exposure = min(max(exposure, target - half_width), target + half_width)
        exposure = min(max(exposure, -MAX_EXPOSURE), MAX_EXPOSURE)
    return float(exposure)


class Strategy(BaseStrategy):
    universe = ["IWD", "IWN", "IWF", "IWO"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if not ctx.is_month_end:
            month_end = month_end.iloc[:-1]
        monthly = month_end.pct_change().iloc[1:].dropna()
        if len(monthly) < MIN_RETURNS:
            return {t: 0.0 for t in self.universe}

        spread = 0.5 * (monthly["IWD"] + monthly["IWN"]) - 0.5 * (monthly["IWF"] + monthly["IWO"])
        f = _exposure(spread.to_numpy(dtype=float))
        return {"IWD": LEG * f, "IWN": LEG * f, "IWF": -LEG * f, "IWO": -LEG * f}
