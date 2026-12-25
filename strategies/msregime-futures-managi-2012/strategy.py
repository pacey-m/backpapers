"""Markov-switching variance regimes on non-equity futures.

Paper: Managi, S., Okimoto, T. and Matsuda, A. (2012), "Do socially responsible
investment indexes outperform conventional indexes?", Applied Financial
Economics. doi:10.1080/09603107.2012.665593
(The long-short timing rule on futures is an extension of the paper, not a
strategy it tests.)

Rules (meta.json "rules"):
1. Universe: the futures ZN=F, ZB=F, GC=F, HG=F, CL=F, ZC=F, ZS=F, 6E=F, 6J=F
   and 6A=F. Decide on the last session of each week, separately for each market.
2. Take the last available close of each calendar week up to and including the
   decision date and compute simple weekly returns. Use the most recent 135
   weekly returns, or all of them if fewer are available. A market with fewer
   than 104 weekly returns gets weight 0.
3. Fit a two-state Markov-switching model to those returns by maximum
   likelihood: in state s the weekly return is normal with mean mu_s and
   variance var_s (both switch), and the state follows a first-order Markov
   chain with constant transition probabilities. Estimate it with the EM
   algorithm (Hamilton filter and Kim smoother), re-estimated from scratch at
   every decision date.
4. Starting values: split the returns at the median absolute deviation from the
   sample mean. State 0 takes the mean and variance of the calmer half and state
   1 those of the other half. Both probabilities of staying in the same state are
   0.95, and the initial state probabilities are 0.5 each.
5. Run at most 200 EM iterations and stop earlier when the log-likelihood
   improves by less than 1e-6. Keep each state variance at or above 5% of the
   sample variance, and each transition probability between 0.001 and 0.999.
6. The high-variance state is the one with the larger fitted variance. Compute
   its filtered probability for the latest week, using only data up to the
   decision date.
7. If that probability is above 0.5, the market's weight is -0.10 (short).
   Otherwise it is +0.10 (long). The estimated means do not affect the direction.
8. Each market has a fixed 10% notional slice, so gross exposure is at most 1.0.
   Slices of markets without enough data stay empty. Weights are reset every week.

Implementation notes
* Calendar weeks run Monday to Sunday; empty weeks are dropped. On the engine's
  forced initial decision the current week may be partial, and its latest close
  is used.
* Returns that are non-finite, or computed from a non-positive price, are dropped
  before taking the last 135.
* Returns are scaled by 100 for numerical stability. Variances are maximum
  likelihood (divided by n), and the 5% floor also applies to starting values.
* Starting split: absolute deviations at or below their median form the calmer
  half.
* The initial state probabilities stay at 0.5 during EM and serve directly as
  the first prediction of the filter.
* A market with zero sample variance, an empty starting half or a non-finite fit
  gets weight 0.
* lookback = 700 sessions (about 144 weeks) covers the 136 weekly closes needed.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MAX_RETURNS = 135
MIN_RETURNS = 104
RETURN_SCALE = 100.0
MAX_ITER = 200
TOLERANCE = 1e-6
VAR_FLOOR_SHARE = 0.05
MIN_TRANSITION = 0.001
MAX_TRANSITION = 0.999
START_STAY = 0.95
START_PROB = 0.5
THRESHOLD = 0.5
SLICE = 0.10
TINY = 1e-300


def weekly_returns(close: pd.Series) -> np.ndarray:
    """Most recent simple returns between the last closes of calendar weeks."""
    daily = close.dropna()
    weekly = daily.groupby(daily.index.to_period("W-SUN")).last()
    levels = weekly.to_numpy(dtype=float)
    previous, current = levels[:-1], levels[1:]
    valid = (previous > 0.0) & (current > 0.0)
    returns = current[valid] / previous[valid] - 1.0
    return returns[np.isfinite(returns)][-MAX_RETURNS:]


def hamilton_filter(
    values: list[float],
    means: tuple[float, float],
    variances: tuple[float, float],
    stay: tuple[float, float],
) -> tuple[list[tuple[float, float]], list[tuple[float, float]], float]:
    """Predicted and filtered state probabilities and the log-likelihood."""
    mean0, mean1 = means
    var0, var1 = variances
    p00, p11 = stay
    p01, p10 = 1.0 - p00, 1.0 - p11
    const0 = -0.5 * math.log(2.0 * math.pi * var0)
    const1 = -0.5 * math.log(2.0 * math.pi * var1)

    predicted: list[tuple[float, float]] = []
    filtered: list[tuple[float, float]] = []
    loglik = 0.0
    prior0, prior1 = START_PROB, START_PROB
    for value in values:
        log0 = const0 - 0.5 * (value - mean0) ** 2 / var0
        log1 = const1 - 0.5 * (value - mean1) ** 2 / var1
        peak = max(log0, log1)
        joint0 = prior0 * math.exp(log0 - peak)
        joint1 = prior1 * math.exp(log1 - peak)
        total = max(joint0 + joint1, TINY)
        post0, post1 = joint0 / total, joint1 / total
        loglik += math.log(total) + peak
        predicted.append((prior0, prior1))
        filtered.append((post0, post1))
        prior0 = post0 * p00 + post1 * p10
        prior1 = post0 * p01 + post1 * p11
    return predicted, filtered, loglik


def kim_smoother(
    predicted: list[tuple[float, float]],
    filtered: list[tuple[float, float]],
    stay: tuple[float, float],
) -> tuple[np.ndarray, np.ndarray]:
    """Smoothed state probabilities and summed smoothed transition probabilities."""
    p00, p11 = stay
    p01, p10 = 1.0 - p00, 1.0 - p11
    count = len(filtered)
    smoothed = np.zeros((count, 2))
    next0, next1 = filtered[-1]
    smoothed[-1] = (next0, next1)
    sum00 = sum01 = sum10 = sum11 = 0.0
    for i in range(count - 2, -1, -1):
        post0, post1 = filtered[i]
        ratio0 = next0 / max(predicted[i + 1][0], TINY)
        ratio1 = next1 / max(predicted[i + 1][1], TINY)
        joint00 = post0 * p00 * ratio0
        joint01 = post0 * p01 * ratio1
        joint10 = post1 * p10 * ratio0
        joint11 = post1 * p11 * ratio1
        sum00 += joint00
        sum01 += joint01
        sum10 += joint10
        sum11 += joint11
        next0, next1 = joint00 + joint01, joint10 + joint11
        smoothed[i] = (next0, next1)
    transitions = np.array([[sum00, sum01], [sum10, sum11]])
    return smoothed, transitions


def high_variance_probability(returns: np.ndarray) -> float | None:
    """Fit the two-state model; filtered probability of the high-variance state now."""
    data = returns * RETURN_SCALE
    sample_var = float(np.var(data))
    if not (math.isfinite(sample_var) and sample_var > 0.0):
        return None
    floor = VAR_FLOOR_SHARE * sample_var

    deviation = np.abs(data - data.mean())
    calm = deviation <= np.median(deviation)
    if calm.all() or not calm.any():
        return None
    means = (float(data[calm].mean()), float(data[~calm].mean()))
    variances = (
        max(float(np.var(data[calm])), floor),
        max(float(np.var(data[~calm])), floor),
    )
    stay = (START_STAY, START_STAY)

    values = data.tolist()
    previous = -math.inf
    predicted, filtered, loglik = hamilton_filter(values, means, variances, stay)
    for _ in range(MAX_ITER):
        if not math.isfinite(loglik):
            return None
        if loglik - previous < TOLERANCE:
            break
        previous = loglik

        smoothed, transitions = kim_smoother(predicted, filtered, stay)
        occupancy = smoothed.sum(axis=0)
        leaving = transitions.sum(axis=1)
        if not (np.all(occupancy > TINY) and np.all(leaving > TINY)):
            return None
        new_means = (smoothed * data[:, None]).sum(axis=0) / occupancy
        new_vars = (smoothed * (data[:, None] - new_means) ** 2).sum(axis=0) / occupancy
        means = (float(new_means[0]), float(new_means[1]))
        variances = (max(float(new_vars[0]), floor), max(float(new_vars[1]), floor))
        stay = (
            min(max(float(transitions[0, 0] / leaving[0]), MIN_TRANSITION), MAX_TRANSITION),
            min(max(float(transitions[1, 1] / leaving[1]), MIN_TRANSITION), MAX_TRANSITION),
        )
        predicted, filtered, loglik = hamilton_filter(values, means, variances, stay)

    high = 1 if variances[1] >= variances[0] else 0
    probability = filtered[-1][high]
    if not (math.isfinite(loglik) and math.isfinite(probability)):
        return None
    return probability


class Strategy(BaseStrategy):
    universe = [
        "ZN=F", "ZB=F", "GC=F", "HG=F", "CL=F",
        "ZC=F", "ZS=F", "6E=F", "6J=F", "6A=F",
    ]
    rebalance = "W"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target: dict[str, float] = {}
        for ticker in self.universe:
            target[ticker] = 0.0
            returns = weekly_returns(prices[ticker])
            if len(returns) < MIN_RETURNS:
                continue
            probability = high_variance_probability(returns)
            if probability is None:
                continue
            target[ticker] = -SLICE if probability > THRESHOLD else SLICE
        return target
