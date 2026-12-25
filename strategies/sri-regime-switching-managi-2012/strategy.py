"""Markov-switching bull/bear timing on SRI and country equity indexes.

Paper: Managi, S., Okimoto, T. and Matsuda, A. (2012), "Do socially responsible
investment indexes outperform conventional indexes?", Applied Financial
Economics. doi:10.1080/09603107.2012.665593
(The timing rule is an extension of the paper, not something it tests.)

Rules (meta.json "rules"):
1. Three markets, DSI (US), EWU (UK) and EWJ (Japan), each with a slice of one
   third of NAV in absolute exposure.
2. Decide on the last session of each week. For each ETF, take the adjusted close
   on the last session of every week in the available window (including the
   decision date) and compute simple weekly returns. Use the most recent 130
   weekly returns, or all of them if fewer are available. With fewer than 104,
   that ETF's weight is 0.
3. For each ETF separately, fit a two-state Markov-switching model by maximum
   likelihood with the EM (Baum-Welch) algorithm: returns are Gaussian with a
   state-specific mean and variance, and the state follows a first-order Markov
   chain with a constant 2x2 transition matrix.
4. Start the EM at every decision date from the same values: both means equal to
   the sample mean; variances equal to 0.5 and 2.0 times the sample variance;
   probability of staying in the same state 0.95 for both states; initial state
   probabilities 0.5 each. Run at most 200 iterations and stop earlier when the
   log-likelihood improves by less than 1e-6. Keep each state's variance at or
   above 0.05 times the sample variance.
5. The bear regime is the state with the larger fitted variance; the other is the
   bull regime.
6. Compute the filtered (not look-ahead) probability of the bear regime at the
   last weekly return, using the fitted parameters and the Hamilton filter.
7. If the bear probability is above 0.5, set the ETF's weight to -1/3 (short).
   Otherwise set it to +1/3 (long).
8. Uninvested capital stays in cash. The positions are expected to be short a
   minority of the time, mainly during turbulent periods.

Implementation notes
* Weeks end on Friday (W-FRI); the weekly close is the last available close of
  each week. NaNs are dropped per ETF. (The engine's one forced initial decision
  may fall mid-week; the latest close then stands in for that week's close.)
* lookback = 660 sessions covers the 131 weekly closes behind 130 returns.
* "Sample variance" uses the n - 1 denominator.
* The forward-backward recursions are scaled at every step, and the emission
  densities are scaled by their row maximum, to avoid underflow.
* As a numerical safeguard from the extraction notes, fitted transition
  probabilities are clipped to [0.001, 0.999] and each row renormalised.
* An "iteration" is one parameter update. The filtered probability always uses
  the last parameters.
* A window with zero return variance cannot be fitted; its weight is 0.
* Full target weights are returned on every weekly decision.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 1.0 / 3.0
MAX_RETURNS = 130
MIN_RETURNS = 104
MAX_ITER = 200
TOLERANCE = 1e-6
INIT_VAR_MULTIPLES = (0.5, 2.0)
INIT_STAY = 0.95
VAR_FLOOR_MULTIPLE = 0.05
TRANS_MIN = 0.001
TRANS_MAX = 0.999
BEAR_THRESHOLD = 0.5


def _forward(
    dens: list[list[float]], trans: list[list[float]], init: list[float]
) -> tuple[list[tuple[float, float]], list[float]]:
    """Scaled Hamilton filter: filtered state probabilities and scale factors."""
    (p00, p01), (p10, p11) = trans
    a0, a1 = init
    alpha: list[tuple[float, float]] = []
    scale: list[float] = []
    for t, (b0, b1) in enumerate(dens):
        if t > 0:
            a0, a1 = a0 * p00 + a1 * p10, a0 * p01 + a1 * p11
        a0 *= b0
        a1 *= b1
        total = a0 + a1
        a0 /= total
        a1 /= total
        alpha.append((a0, a1))
        scale.append(total)
    return alpha, scale


def _backward(
    dens: list[list[float]], trans: list[list[float]], scale: list[float]
) -> list[tuple[float, float]]:
    """Scaled backward recursion, using the filter's scale factors."""
    (p00, p01), (p10, p11) = trans
    beta = [(1.0, 1.0)] * len(dens)
    g0, g1 = 1.0, 1.0
    for t in range(len(dens) - 2, -1, -1):
        b0, b1 = dens[t + 1]
        v0 = b0 * g0 / scale[t + 1]
        v1 = b1 * g1 / scale[t + 1]
        g0, g1 = p00 * v0 + p01 * v1, p10 * v0 + p11 * v1
        beta[t] = (g0, g1)
    return beta


def _bear_probability(returns: np.ndarray) -> float | None:
    """Fit the two-state model by EM; filtered bear probability at the last return."""
    sample_mean = float(returns.mean())
    sample_var = float(returns.var(ddof=1))
    if not sample_var > 0.0:
        return None

    means = np.array([sample_mean, sample_mean])
    variances = np.array([m * sample_var for m in INIT_VAR_MULTIPLES])
    trans = np.array([[INIT_STAY, 1.0 - INIT_STAY], [1.0 - INIT_STAY, INIT_STAY]])
    init = np.array([0.5, 0.5])
    floor = VAR_FLOOR_MULTIPLE * sample_var
    previous = -math.inf

    for iteration in range(MAX_ITER + 1):
        log_dens = -0.5 * (
            np.log(2.0 * math.pi * variances)
            + (returns[:, None] - means) ** 2 / variances
        )
        shift = log_dens.max(axis=1)
        dens = np.exp(log_dens - shift[:, None])
        dens_list = dens.tolist()
        trans_list = trans.tolist()
        alpha_list, scale_list = _forward(dens_list, trans_list, init.tolist())
        loglik = sum(math.log(c) for c in scale_list) + float(shift.sum())
        if iteration == MAX_ITER or loglik - previous < TOLERANCE:
            break
        previous = loglik

        # E-step: smoothed state probabilities and expected transition counts.
        alpha = np.array(alpha_list)
        beta = np.array(_backward(dens_list, trans_list, scale_list))
        gamma = alpha * beta
        gamma = gamma / gamma.sum(axis=1, keepdims=True)
        ahead = dens * beta / np.array(scale_list)[:, None]
        counts = trans * (alpha[:-1].T @ ahead[1:])

        # M-step.
        init = gamma[0]
        trans = counts / np.maximum(counts.sum(axis=1, keepdims=True), 1e-300)
        trans = np.clip(trans, TRANS_MIN, TRANS_MAX)
        trans = trans / trans.sum(axis=1, keepdims=True)
        mass = np.maximum(gamma.sum(axis=0), 1e-300)
        means = (gamma * returns[:, None]).sum(axis=0) / mass
        variances = (gamma * (returns[:, None] - means) ** 2).sum(axis=0) / mass
        variances = np.maximum(variances, floor)

    bear = int(np.argmax(variances))
    return float(alpha_list[-1][bear])


class Strategy(BaseStrategy):
    universe = ["DSI", "EWU", "EWJ"]
    rebalance = "W"
    lookback = 660

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target: dict[str, float] = {}
        for ticker in self.universe:
            closes = prices[ticker].dropna()
            weekly = closes.groupby(closes.index.to_period("W-FRI")).last()
            values = weekly.to_numpy(dtype=float)
            returns = (values[1:] / values[:-1] - 1.0)[-MAX_RETURNS:]

            if len(returns) < MIN_RETURNS:
                target[ticker] = 0.0
                continue

            bear = _bear_probability(returns)
            if bear is None or not math.isfinite(bear):
                target[ticker] = 0.0
            else:
                target[ticker] = -SLICE if bear > BEAR_THRESHOLD else SLICE
        return target
