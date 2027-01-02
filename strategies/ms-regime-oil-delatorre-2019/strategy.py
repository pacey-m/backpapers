"""Markov-switching volatility regime timing of WTI crude oil.

Paper: De la Torre-Torres, O. V., Galeana Figueroa, E. and Álvarez-García, J.
(2019), "A Test of Using Markov-Switching GARCH Models in Oil and Natural Gas
Trading", Energies 13(1), 129. doi:10.3390/en13010129

Rules (meta.json "rules"):
1. On the last session of each week, take the weekly closing (settlement) price
   of the front WTI crude oil future (CL=F) and compute weekly log returns,
   r_t = ln(P_t / P_{t-1}), from the back-adjusted series.
2. Estimate on an expanding window: every weekly return from the start of the
   available history up to and including the decision week. Hold cash until at
   least 195 weekly returns exist, which matches the length of the paper's
   pre-simulation sample.
3. Remove the ordinary (single-regime) arithmetic mean of the window's returns
   from each return: e_t = r_t - mean(r).
4. Re-fit every week, by maximum likelihood, a two-regime Markov-switching model
   on e_t. Each regime is Gaussian with zero mean and its own constant variance
   (no ARCH or GARCH terms), and the 2x2 transition matrix is constant over time.
   Label regime 1 as the one with the lower standard deviation and regime 2 as
   the one with the higher.
5. Forecast the probability of the high-volatility regime next week from the
   probabilities at the last week T of the window and the transition matrix:
   p2(T+1) = xi1(T) * P(1 to 2) + xi2(T) * P(2 to 2).
6. If p2(T+1) is 0.5 or less, hold a long CL=F position with notional equal to
   100% of NAV. If it is above 0.5, hold nothing (cash). No short positions and
   no leverage. The paper's average exposure implies the rule is out of the
   market only about 10% of the time.

Implementation notes
* The weekly price is the last available daily price in each calendar week
  (Monday to Sunday) up to the decision date. On the engine's forced first
  decision, which need not be a week-end, the latest close stands for its week.
* The model is fitted by Baum-Welch EM (Hamilton filter and Kim smoother) with
  fixed starting values: variances 0.5 and 2.5 times the sample variance of e,
  staying probabilities 0.95, initial state probabilities 0.5. The initial
  probabilities are then updated from the smoothed ones at t = 1. It stops when
  the log-likelihood gain is below 1e-8 or after 500 updates. Variances are
  floored at 1e-8 and transition probabilities kept in [1e-6, 1 - 1e-6].
* Each week's fit starts from the same values, so no state is kept between calls.
* If the fit gives non-finite values, the previous position is kept.
* lookback = 950 sessions is about the 196 weeks that give 195 weekly returns.
  expanding = True passes every session since the history begins.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "CL=F"
MIN_RETURNS = 195
THRESHOLD = 0.5
WEIGHT = 1.0

START_VAR_LOW = 0.5
START_VAR_HIGH = 2.5
START_SWITCH = 0.05
START_PROB = 0.5
TOLERANCE = 1e-8
MAX_ITERATIONS = 500
VAR_FLOOR = 1e-8
PROB_FLOOR = 1e-6


def _clip_prob(p: float) -> float:
    return min(max(p, PROB_FLOOR), 1.0 - PROB_FLOOR)


def _high_vol_forecast(e: np.ndarray) -> float | None:
    """Fit the two-regime model to ``e`` and return next week's high-volatility probability."""
    squared = e ** 2
    sample_var = float(squared.mean())
    var1 = max(START_VAR_LOW * sample_var, VAR_FLOOR)
    var2 = max(START_VAR_HIGH * sample_var, VAR_FLOOR)
    p12 = START_SWITCH
    p21 = START_SWITCH
    start1 = START_PROB
    e2 = squared.tolist()
    n = len(e2)
    previous = -math.inf

    for iteration in range(MAX_ITERATIONS + 1):
        # Densities are scaled by the larger one of each week to avoid underflow.
        log1 = -0.5 * (math.log(2.0 * math.pi * var1) + squared / var1)
        log2 = -0.5 * (math.log(2.0 * math.pi * var2) + squared / var2)
        peak = np.maximum(log1, log2)
        dens1 = np.exp(log1 - peak).tolist()
        dens2 = np.exp(log2 - peak).tolist()
        loglik = float(peak.sum())

        # Hamilton filter.
        predicted = [0.0] * n
        filtered = [0.0] * n
        prior1 = start1
        for t in range(n):
            predicted[t] = prior1
            joint1 = prior1 * dens1[t]
            joint2 = (1.0 - prior1) * dens2[t]
            total = joint1 + joint2
            if not total > 0.0:
                return None
            f1 = joint1 / total
            filtered[t] = f1
            loglik += math.log(total)
            prior1 = f1 * (1.0 - p12) + (1.0 - f1) * p21

        if not math.isfinite(loglik):
            return None
        if loglik - previous < TOLERANCE or iteration == MAX_ITERATIONS:
            break
        previous = loglik

        # Kim smoother, accumulating the expected counts for the update.
        s1 = filtered[-1]
        weight1 = s1
        weight2 = 1.0 - s1
        sum_sq1 = s1 * e2[-1]
        sum_sq2 = (1.0 - s1) * e2[-1]
        n11 = n12 = n21 = n22 = 0.0
        for t in range(n - 2, -1, -1):
            f1 = filtered[t]
            f2 = 1.0 - f1
            ratio1 = s1 / predicted[t + 1]
            ratio2 = (1.0 - s1) / (1.0 - predicted[t + 1])
            x11 = f1 * (1.0 - p12) * ratio1
            x12 = f1 * p12 * ratio2
            x21 = f2 * p21 * ratio1
            x22 = f2 * (1.0 - p21) * ratio2
            n11 += x11
            n12 += x12
            n21 += x21
            n22 += x22
            s1 = x11 + x12
            s2 = x21 + x22
            weight1 += s1
            weight2 += s2
            sum_sq1 += s1 * e2[t]
            sum_sq2 += s2 * e2[t]

        # Maximisation step.
        if n11 + n12 > 0.0:
            p12 = _clip_prob(n12 / (n11 + n12))
        if n21 + n22 > 0.0:
            p21 = _clip_prob(n21 / (n21 + n22))
        if weight1 > 0.0:
            var1 = max(sum_sq1 / weight1, VAR_FLOOR)
        if weight2 > 0.0:
            var2 = max(sum_sq2 / weight2, VAR_FLOOR)
        start1 = min(max(s1, 0.0), 1.0)

    # Label the regimes by variance, then forecast one week ahead.
    xi1 = filtered[-1]
    xi2 = 1.0 - xi1
    p22 = 1.0 - p21
    if var1 > var2:
        xi1, xi2 = xi2, xi1
        p12, p22 = p21, 1.0 - p12
    forecast = xi1 * p12 + xi2 * p22
    return forecast if math.isfinite(forecast) else None


class Strategy(BaseStrategy):
    universe = ["CL=F"]
    rebalance = "W"
    lookback = 950
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        daily = prices[TICKER].dropna()
        daily = daily[daily > 0.0]
        weekly = daily.groupby(daily.index.to_period("W")).last()
        returns = np.diff(np.log(weekly.to_numpy(dtype=float)))
        returns = returns[np.isfinite(returns)]
        if len(returns) < MIN_RETURNS:
            return {TICKER: 0.0}

        p_high = _high_vol_forecast(returns - returns.mean())
        if p_high is None:
            return None
        return {TICKER: WEIGHT if p_high <= THRESHOLD else 0.0}
