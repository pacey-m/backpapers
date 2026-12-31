"""Three-month currency momentum with a CRRA-fitted portfolio coefficient.

Paper: Mikhailov, A. Yu. (2018), "The Yield of the Carry Trade Strategy",
Finance: Theory and Practice 22(3), 52-63. doi:10.26794/2587-5671-2018-22-3-52-63

Rules (meta.json "rules"):
1. Universe: the foreign currencies EUR, JPY, GBP, CHF, AUD and NZD, each
   measured against USD through EUR_USD, USD_JPY, GBP_USD, USD_CHF, AUD_USD and
   NZD_USD. Express every price as dollars per unit of foreign currency,
   inverting USD_JPY and USD_CHF. N = 6.
2. Signal at each month-end t: MOM_i = the cumulative spot appreciation of
   currency i against the dollar over the last three months, i.e.
   S_i(t) / S_i(month-end three months earlier) - 1, using month-end closes.
3. Standardise across currencies at each month-end:
   x_i(t) = (MOM_i(t) - mean of MOM(t)) / standard deviation of MOM(t) over the
   six currencies (sample standard deviation, our choice).
4. Portfolio form: the weight of currency i is w_i(t) = theta * x_i(t) / N, where
   theta is one scalar applied to all currencies, free to take either sign.
   Positive w_i means long the foreign currency against the dollar.
5. Fit theta at each month-end by maximising the average over past months s of
   U(r_p(s+1)), with U(r) = (1+r)^(1-gamma) / (1-gamma) and gamma = 4 (our
   choice). r_p(s+1) = sum over i of theta * x_i(s) / N * r_i(s+1). r_i(s+1) is
   the spot return of currency i from month-end s to s+1 plus one twelfth of its
   annual interest-rate advantage over the dollar at s. Use every completed month
   in the available price window (about 700 sessions), requiring at least 24
   observations (our choice).
6. Rebalance on the last session of each month and hold for one month (our
   choice). Convert to pair weights: for EUR_USD, GBP_USD, AUD_USD and NZD_USD
   the weight is w_i; for USD_JPY and USD_CHF it is -w_i. If the sum of absolute
   weights exceeds 2, scale all weights down proportionally to 2.

Implementation notes
* Month-end closes are the last close of each calendar month in the window. The
  latest close stands for the current month-end in the signal. On the engine's
  forced initial decision (not a month-end), the unfinished month is left out of
  the fit.
* The engine exposes only the decision-date interest-rate difference, so it is
  applied to all past months in the fit. ctx.carry is r(base) - r(quote); its
  sign is flipped for USD_JPY and USD_CHF to give foreign minus USD.
* theta solves the first-order condition of the concave objective by bisection,
  over the interval where every 1 + theta * z_s > 0, clipped to [-100, 100]
  (numerical choice), with z_s = sum_i x_i(s) * r_i(s+1) / N. The gross cap is
  applied only after the fit.
* No positions if there are fewer than 24 observations, the current
  cross-sectional standard deviation is zero, or a pair's carry is missing.
  Past months with zero cross-sectional deviation are left out of the fit.
* lookback = 700 weekdays (about 32 month-ends).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = ["EUR_USD", "USD_JPY", "GBP_USD", "USD_CHF", "AUD_USD", "NZD_USD"]
INVERTED = ["USD_JPY", "USD_CHF"]  # USD is the base currency
MOM_MONTHS = 3
GAMMA = 4.0
MIN_OBS = 24
THETA_LIMIT = 100.0
BISECTION_STEPS = 100
MAX_GROSS = 2.0


def fit_theta(z: np.ndarray) -> float:
    """Theta maximising the mean CRRA utility of the returns theta * z."""
    z_max = float(z.max())
    z_min = float(z.min())
    if z_max == 0.0 and z_min == 0.0:
        return 0.0
    low = max(-THETA_LIMIT, -1.0 / z_max) if z_max > 0.0 else -THETA_LIMIT
    high = min(THETA_LIMIT, -1.0 / z_min) if z_min < 0.0 else THETA_LIMIT
    for _ in range(BISECTION_STEPS):
        mid = 0.5 * (low + high)
        slope = float(np.mean(z * (1.0 + mid * z) ** (-GAMMA)))
        if slope > 0.0:
            low = mid
        else:
            high = mid
    return 0.5 * (low + high)


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "USD_JPY", "GBP_USD", "USD_CHF", "AUD_USD", "NZD_USD"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {pair: 0.0 for pair in PAIRS}
        if any(pair not in ctx.carry for pair in PAIRS):
            return flat

        # +1 where the foreign currency is the base, -1 where USD is the base.
        sign = pd.Series({pair: -1.0 if pair in INVERTED else 1.0 for pair in PAIRS})

        month_end = prices[PAIRS].groupby(prices.index.to_period("M")).last()
        # Dollars per unit of foreign currency.
        spot = pd.DataFrame(
            {p: 1.0 / month_end[p] if p in INVERTED else month_end[p] for p in PAIRS}
        )

        momentum = spot / spot.shift(MOM_MONTHS) - 1.0
        deviation = momentum.std(axis=1, ddof=1)
        score = momentum.sub(momentum.mean(axis=1), axis=0).div(
            deviation.where(deviation > 0.0), axis=0
        )
        current = score.iloc[-1]
        if current.isna().any():
            return flat

        # Fit on completed months only: x(s) paired with r(s+1).
        completed = len(spot) if ctx.is_month_end else len(spot) - 1
        rate_advantage = pd.Series({p: float(ctx.carry[p]) for p in PAIRS}) * sign
        fit_spot = spot.iloc[:completed]
        excess = (fit_spot / fit_spot.shift(1) - 1.0).add(rate_advantage / 12.0, axis=1)
        next_excess = excess.shift(-1)
        z = (score.iloc[:completed] * next_excess).sum(axis=1, min_count=len(PAIRS))
        z = (z / len(PAIRS)).dropna()
        if len(z) < MIN_OBS:
            return flat

        theta = fit_theta(z.to_numpy(dtype=float))
        weight = theta * current / len(PAIRS) * sign
        gross = float(weight.abs().sum())
        if gross > MAX_GROSS:
            weight = weight * (MAX_GROSS / gross)
        return {pair: float(weight[pair]) for pair in PAIRS}
