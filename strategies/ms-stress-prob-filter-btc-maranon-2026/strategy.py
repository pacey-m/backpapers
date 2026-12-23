"""Two-state volatility regime stress filter on Bitcoin.

Paper: Marañon Quiñones, W. M. (2026), "Persistence, duration and transition
dynamics between stability and exchange-rate stress regimes in Bolivia's
parallel dollar market (2024-2026): evidence from an autoregressive
Markov-switching model", SocArXiv (OSF Preprints). doi:10.31235/osf.io/jgcpt_v1

Rules (meta.json "rules"):
1. Daily decision on each UTC day, using the last 365 daily log returns of
   BTC-USD up to and including the decision day.
2. Estimate the two state variances on that window. Rank days by squared
   return. Stress variance is the mean squared return of the top 30% of days.
   Calm variance is the mean squared return of the bottom 70%. Both states
   have zero mean.
3. Fixed transition probabilities taken from the paper's durations:
   P(calm to calm) = 1 - 1/11.25 = 0.9111 and
   P(stress to stress) = 1 - 1/4.77 = 0.7904.
4. Run the Hamilton filter forward through the 365 returns. Start from the
   stationary distribution, which is about 70.2% calm. Update with the
   Gaussian likelihood of each return in each state.
5. Compute the one-day-ahead stress probability:
   P(stress at t+1) = P(stress at t | data) * 0.7904
                      + P(calm at t | data) * 0.0889.
6. If the one-day-ahead stress probability is below 0.5, target weight +1.0
   in BTC-USD. Otherwise target weight 0, held in cash. No shorting.
7. Trades execute at the next close under engine rules. Expect to be out of
   the market roughly 20-35% of the time.

Implementation notes
* lookback = 366 daily closes give exactly 365 log returns. Fewer than 365
  valid returns, or any NaN/non-positive price, means weight 0.
* "Top 30%" of 365 days is floor(0.3 * 365) = 109 days (simplest reading);
  the remaining 256 days are the calm set.
* The stationary distribution is used as the prior for the first return;
  after each update the filtered probabilities are normalised to sum to one,
  then propagated with the transition matrix. Likelihoods are combined in log
  space to avoid underflow on extreme returns.
* Degenerate data (calm variance <= 0, or stress variance <= calm variance)
  gives weight 0.
* The rule is a state (in / out). When the target state equals the current
  state (holding BTC and staying in, or flat and staying out) the strategy
  returns None, so the position is not rebalanced every day; a held +1.0
  position on its own stays at 100% of NAV anyway.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
WINDOW = 365
STRESS_SHARE = 0.30
P_CC = 1.0 - 1.0 / 11.25
P_SS = 1.0 - 1.0 / 4.77
THRESHOLD = 0.5
WEIGHT_IN = 1.0


def _stress_prob_next(r: np.ndarray) -> float | None:
    """One-day-ahead stress probability, or None if the data are degenerate."""
    sq = r ** 2
    order = np.sort(sq)  # ascending
    k = int(math.floor(STRESS_SHARE * len(sq)))
    if k <= 0 or k >= len(sq):
        return None
    var_s = float(order[-k:].mean())
    var_c = float(order[:-k].mean())
    if not (var_c > 0.0) or not (var_s > var_c):
        return None

    p_cs = 1.0 - P_CC
    p_sc = 1.0 - P_SS
    pred_c = p_sc / (p_sc + p_cs)  # stationary calm probability (~0.702)
    pred_s = 1.0 - pred_c

    ll_c = -0.5 * (np.log(2.0 * np.pi * var_c) + sq / var_c)
    ll_s = -0.5 * (np.log(2.0 * np.pi * var_s) + sq / var_s)

    filt_c, filt_s = pred_c, pred_s
    for i in range(len(r)):
        m = max(ll_c[i], ll_s[i])
        a_c = pred_c * math.exp(ll_c[i] - m)
        a_s = pred_s * math.exp(ll_s[i] - m)
        total = a_c + a_s
        if not (total > 0.0) or not math.isfinite(total):
            return None
        filt_c, filt_s = a_c / total, a_s / total
        pred_c = filt_c * P_CC + filt_s * p_sc
        pred_s = filt_c * p_cs + filt_s * P_SS

    return filt_s * P_SS + filt_c * p_cs


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        px = prices[TICKER].to_numpy(dtype=float)[-(WINDOW + 1):]
        target = 0.0
        if len(px) == WINDOW + 1 and np.all(np.isfinite(px)) and np.all(px > 0.0):
            r = np.diff(np.log(px))
            p_next = _stress_prob_next(r)
            if p_next is not None and math.isfinite(p_next) and p_next < THRESHOLD:
                target = WEIGHT_IN

        held = ctx.holdings.get(TICKER, 0.0) > 0.0
        if (target > 0.0) == held:
            return None
        return {TICKER: float(target)}
