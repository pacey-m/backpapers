"""Optimal currency carry portfolio (rate spread, carry sign and 3-month momentum).

Paper: Mikhailov, A. Yu. (2018), "The Yield of the Carry Trade Strategy",
Finance: Theory and Practice 22(3), 52-63. doi:10.26794/2587-5671-2018-22-3-52-63

Rules (meta.json "rules"):
1. Universe: the six foreign currencies of the paper that our data covers (EUR,
   JPY, GBP, CHF, AUD, NZD), each measured against the US dollar, so N = 6. For
   every currency work with its price in US dollars per unit (EUR_USD, GBP_USD,
   AUD_USD, NZD_USD as quoted; 1/USD_JPY and 1/USD_CHF) and its annual interest
   differential d = foreign rate minus US rate (the pair's differential as given
   for the first four, its negative for USD_JPY and USD_CHF).
2. Decide on the last session of each month (our choice) and hold the positions
   until the next month-end.
3. Signal SIGN: +1 if the currency trades at a forward discount to the dollar,
   meaning its interest rate is above the US rate (d > 0), and -1 if it trades at
   a premium (d < 0). Use 0 if d is exactly zero (our choice).
4. Signal FD: the forward discount, measured by d, standardised across the six
   currencies on that date: subtract the cross-sectional mean and divide by the
   cross-sectional standard deviation (sample standard deviation, our choice).
5. Signal MOM: the currency's cumulative spot appreciation against the dollar
   over the last three months, taken as the month-end price divided by the
   month-end price three month-ends earlier, minus 1, then standardised across
   the six currencies in the same way as FD.
6. Weight of currency i: x_i = (a*FD_i + b*MOM_i + c*SIGN_i) / 6. The three
   coefficients a, b, c are the same for all currencies and are treated as
   constant over the estimation sample. A positive x_i is long the currency
   against the dollar and a negative one is short.
7. At each month-end estimate a, b, c by maximising the average over past months
   s of U(r_p) = (1 + r_p)^(1 - 4) / (1 - 4), a CRRA utility with risk aversion 4
   (our choice of value). Here r_p is the sum over currencies of x_i(s) times
   r_i(s to s+1), where x_i(s) uses the signals known at month-end s and r_i is
   the spot return to month-end s+1 plus d_i(s)/12. The sample is every month in
   the available price history (about 700 sessions) whose signals and following
   return are both known by the decision date; require at least 12 such months
   (our choices). The past d_i(s) is the value at month-end s if the engine
   provides it; otherwise the decision date's d_i is used for all past months
   (our choice). No trading-cost or risk-free term enters the objective (our
   choice).
8. Compute the current x_i from the latest signals and the fitted coefficients.
   If the sum of |x_i| exceeds 2, scale all weights down proportionally to a sum
   of 2 (our choice, engine limit). Map to pairs: weight = x_i for EUR_USD,
   GBP_USD, AUD_USD and NZD_USD, and -x_i for USD_JPY and USD_CHF. Hold no other
   positions.

Implementation notes
* The engine provides only the decision date's interest differentials
  (ctx.carry), so under rule 7 they are used for all past months. FD and SIGN
  are therefore the same in every month of an estimation sample.
* Month-end prices are the last close of each calendar month in the window. The
  decision date's close is the latest one. (At the engine's one forced initial
  decision, which is not a month-end, the latest close stands in for it.)
* lookback = 700 sessions is the price history of rule 7.
* The concave objective is maximised by damped Newton steps from a = b = c = 0,
  with a very small ridge on the Hessian. As a numerical safeguard each
  coefficient is bounded to [-100, 100].
* A signal with zero cross-sectional dispersion is set to 0 for that date.
* Nothing is held if a differential is missing or fewer than 12 estimation
  months are available.
* The gross cap is applied a hair below 2 so that rounding cannot exceed it.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = ["EUR_USD", "USD_JPY", "GBP_USD", "USD_CHF", "AUD_USD", "NZD_USD"]
# +1: the pair is quoted as dollars per foreign unit; -1: foreign units per dollar.
DIRECTION = np.array([1.0, -1.0, 1.0, -1.0, 1.0, 1.0])
N_CURRENCIES = 6
MOM_MONTHS = 3
MIN_MONTHS = 12
RISK_AVERSION = 4.0
MAX_GROSS = 2.0
GROSS_MARGIN = 1e-9
COEF_BOUND = 100.0
RIDGE = 1e-8
MAX_ITERATIONS = 100
MAX_HALVINGS = 50
TOLERANCE = 1e-10
MIN_STD = 1e-12


def _standardise(values: np.ndarray) -> np.ndarray:
    """Cross-sectional z-scores along the last axis (0 where there is no dispersion)."""
    mean = values.mean(axis=-1, keepdims=True)
    std = values.std(axis=-1, ddof=1, keepdims=True)
    valid = std > MIN_STD
    return np.where(valid, (values - mean) / np.where(valid, std, 1.0), 0.0)


def _utility(z: np.ndarray, theta: np.ndarray) -> float:
    """Average CRRA utility; minus infinity if any month loses everything."""
    wealth = 1.0 + z @ theta
    if np.any(wealth <= 0.0):
        return -np.inf
    return float(np.mean(wealth ** (1.0 - RISK_AVERSION)) / (1.0 - RISK_AVERSION))


def _fit(z: np.ndarray) -> np.ndarray:
    """Coefficients (a, b, c) maximising average utility, where r_p = z @ (a, b, c)."""
    theta = np.zeros(z.shape[1])
    best = _utility(z, theta)
    for _ in range(MAX_ITERATIONS):
        wealth = 1.0 + z @ theta
        gradient = (z * (wealth ** -RISK_AVERSION)[:, None]).mean(axis=0)
        curvature = RISK_AVERSION * wealth ** (-RISK_AVERSION - 1.0)
        hessian = (z * curvature[:, None]).T @ z / len(z)  # negated Hessian

        # Coefficients pressed against a bound stay there for this step.
        blocked = ((theta >= COEF_BOUND) & (gradient > 0.0)) | (
            (theta <= -COEF_BOUND) & (gradient < 0.0)
        )
        free = np.flatnonzero(~blocked)
        if free.size == 0:
            break
        step = np.zeros_like(theta)
        step[free] = np.linalg.solve(
            hessian[np.ix_(free, free)] + RIDGE * np.eye(free.size), gradient[free]
        )

        size = 1.0
        improved = False
        for _ in range(MAX_HALVINGS):
            candidate = np.clip(theta + size * step, -COEF_BOUND, COEF_BOUND)
            value = _utility(z, candidate)
            if value > best:
                improved = True
                break
            size *= 0.5
        if not improved:
            break
        change = float(np.max(np.abs(candidate - theta)))
        theta, best = candidate, value
        if change < TOLERANCE:
            break
    return theta


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "USD_JPY", "GBP_USD", "USD_CHF", "AUD_USD", "NZD_USD"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if any(pair not in ctx.carry for pair in PAIRS):
            return {}
        # d = foreign rate minus US rate
        d = DIRECTION * np.array([float(ctx.carry[pair]) for pair in PAIRS])
        if not np.isfinite(d).all():
            return {}

        month_end = prices[PAIRS].groupby(prices.index.to_period("M")).last()
        # US dollars per unit of foreign currency
        usd = month_end.to_numpy(dtype=float) ** DIRECTION
        # Past months s need month-ends s-3 and s+1.
        if len(usd) - MOM_MONTHS - 1 < MIN_MONTHS or not np.isfinite(usd).all():
            return {}

        sign = np.sign(d)
        fd = _standardise(d)
        # Row j of mom belongs to month-end j + MOM_MONTHS; the last row is today.
        mom = _standardise(usd[MOM_MONTHS:] / usd[:-MOM_MONTHS] - 1.0)
        returns = usd[MOM_MONTHS + 1:] / usd[MOM_MONTHS:-1] - 1.0 + d / 12.0

        # Portfolio return in each past month per unit of a, b and c.
        z = np.column_stack(
            [returns @ fd, (mom[:-1] * returns).sum(axis=1), returns @ sign]
        ) / N_CURRENCIES
        a, b, c = _fit(z)

        x = (a * fd + b * mom[-1] + c * sign) / N_CURRENCIES
        gross = float(np.abs(x).sum())
        if gross > MAX_GROSS:
            x = x * ((MAX_GROSS - GROSS_MARGIN) / gross)

        pair_weights = DIRECTION * x
        return {pair: float(w) for pair, w in zip(PAIRS, pair_weights)}
