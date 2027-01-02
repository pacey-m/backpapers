"""Natural gas futures timing with a two-regime Markov-switching volatility model.

Paper: De la Torre-Torres, O. V., Galeana Figueroa, E. and Álvarez-García, J.
(2019), "A Test of Using Markov-Switching GARCH Models in Oil and Natural Gas
Trading", Energies 13(1), 129. doi:10.3390/en13010129

Rules (meta.json "rules"):
1. At the last session of each week, take the weekly closes of NG=F (the last
   settlement of each week, back-adjusted series) and compute weekly log returns
   ln(P_t / P_t-1). Estimate on all weekly returns available up to and including
   the current week (expanding window). At least 195 weekly returns are required,
   the length of the paper's first estimation window. Stay in cash until then.
2. Subtract from every return in the window the arithmetic mean of all returns in
   that window. The model is fitted to these residuals.
3. Fit a Markov-switching model with two regimes to the residuals: Gaussian
   density, zero mean, one constant variance per regime (no ARCH or GARCH terms)
   and a time-fixed 2x2 transition matrix, estimated by maximum likelihood with an
   EM algorithm (our choice of implementation details). Label the regime with the
   lower variance as calm and the one with the higher variance as distress.
4. Forecast the probability of the distress regime for next week from the regime
   probabilities of the latest week and the transition matrix: P(calm now) x
   P(calm to distress) + P(distress now) x P(distress to distress).
5. If the forecast distress probability is 0.5 or less, hold NG=F long with weight
   +1.0. If it is above 0.5, set the weight to 0 (cash). Never short and never use
   leverage. Keep the position until the next weekly decision.

Implementation notes
* Weeks end on Friday (W-FRI); a week's close is its last available settlement up
  to the decision date. On the engine's forced first decision, which need not be a
  week-end, the latest close stands in for the current week's close.
* expanding = True: every weekly return since the history begins is used.
  lookback = 950 sessions (about 196 weeks) gives the 195 returns needed at the
  first decision.
* EM is restarted from the same values at every decision: p11 = p22 = 0.95,
  variances 0.5x and 2x the sample variance of the residuals, initial state
  distribution (0.5, 0.5), then taken from the smoothed probabilities of the first
  observation. Scaled forward-backward recursions; regime means fixed at zero;
  stop when the log-likelihood improves by less than 1e-7 or after 500
  iterations; variances floored at 1e-8.
* The forecast uses the last filtered probability vector, which at the last
  observation equals the smoothed one.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "NG=F"
MIN_RETURNS = 195
STAY_PROB = 0.95
VAR_SCALES = (0.5, 2.0)
TOLERANCE = 1e-7
MAX_ITERATIONS = 500
VAR_FLOOR = 1e-8
TINY = 1e-300
THRESHOLD = 0.5


def _forward(
    d0: list[float], d1: list[float], pi0: float, p00: float, p11: float
) -> tuple[list[float], list[float], list[float]]:
    """Scaled forward recursion: filtered probabilities of both states and the scales."""
    p01, p10 = 1.0 - p00, 1.0 - p11
    alpha0: list[float] = []
    alpha1: list[float] = []
    scales: list[float] = []
    pred0, pred1 = pi0, 1.0 - pi0
    for dens0, dens1 in zip(d0, d1):
        a0, a1 = pred0 * dens0, pred1 * dens1
        scale = a0 + a1
        a0, a1 = a0 / scale, a1 / scale
        alpha0.append(a0)
        alpha1.append(a1)
        scales.append(scale)
        pred0, pred1 = a0 * p00 + a1 * p10, a0 * p01 + a1 * p11
    return alpha0, alpha1, scales


def _distress_forecast(resid: np.ndarray) -> float:
    """Fit the two-regime model by EM and return next week's distress probability."""
    n = len(resid)
    squared = resid ** 2
    sample_var = float(np.var(resid, ddof=1))
    var0 = max(VAR_SCALES[0] * sample_var, VAR_FLOOR)
    var1 = max(VAR_SCALES[1] * sample_var, VAR_FLOOR)
    p00, p11, pi0 = STAY_PROB, STAY_PROB, 0.5
    previous = -math.inf

    for iteration in range(MAX_ITERATIONS + 1):
        # Densities, each row scaled by its larger value to avoid underflow.
        log0 = -0.5 * (math.log(2.0 * math.pi * var0) + squared / var0)
        log1 = -0.5 * (math.log(2.0 * math.pi * var1) + squared / var1)
        top = np.maximum(log0, log1)
        d0 = np.maximum(np.exp(log0 - top), TINY).tolist()
        d1 = np.maximum(np.exp(log1 - top), TINY).tolist()

        alpha0, alpha1, scales = _forward(d0, d1, pi0, p00, p11)
        loglik = float(np.log(scales).sum() + top.sum())
        if loglik - previous < TOLERANCE or iteration == MAX_ITERATIONS:
            break
        previous = loglik

        # Backward recursion: smoothed probabilities and expected transitions.
        p01, p10 = 1.0 - p00, 1.0 - p11
        gamma0 = [0.0] * n
        gamma1 = [0.0] * n
        gamma0[-1], gamma1[-1] = alpha0[-1], alpha1[-1]
        x00 = x01 = x10 = x11 = 0.0
        beta0 = beta1 = 1.0
        for t in range(n - 2, -1, -1):
            w0 = d0[t + 1] * beta0 / scales[t + 1]
            w1 = d1[t + 1] * beta1 / scales[t + 1]
            x00 += alpha0[t] * p00 * w0
            x01 += alpha0[t] * p01 * w1
            x10 += alpha1[t] * p10 * w0
            x11 += alpha1[t] * p11 * w1
            beta0 = p00 * w0 + p01 * w1
            beta1 = p10 * w0 + p11 * w1
            g0, g1 = alpha0[t] * beta0, alpha1[t] * beta1
            gamma0[t] = g0 / (g0 + g1)
            gamma1[t] = g1 / (g0 + g1)

        # M-step (means stay at zero).
        pi0 = gamma0[0]
        if x00 + x01 > 0.0:
            p00 = x00 / (x00 + x01)
        if x10 + x11 > 0.0:
            p11 = x11 / (x10 + x11)
        weight0, weight1 = np.array(gamma0), np.array(gamma1)
        if weight0.sum() > 0.0:
            var0 = max(float(weight0 @ squared / weight0.sum()), VAR_FLOOR)
        if weight1.sum() > 0.0:
            var1 = max(float(weight1 @ squared / weight1.sum()), VAR_FLOOR)

    now0, now1 = alpha0[-1], alpha1[-1]
    if var1 >= var0:  # state 1 is distress
        return now0 * (1.0 - p00) + now1 * p11
    return now0 * p00 + now1 * (1.0 - p11)  # state 0 is distress


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "W"
    lookback = 950
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        daily = prices[TICKER].dropna()
        daily = daily[daily > 0.0]
        weekly = daily.groupby(daily.index.to_period("W-FRI")).last()
        returns = np.diff(np.log(weekly.to_numpy(dtype=float)))
        if len(returns) < MIN_RETURNS:
            return {TICKER: 0.0}
        forecast = _distress_forecast(returns - returns.mean())
        return {TICKER: 0.0 if forecast > THRESHOLD else 1.0}
