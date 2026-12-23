"""Markov-switching stress filter on equity and Treasury futures.

Paper: Marañon Quiñones, W. M. (2026), "Persistence, duration and transition
dynamics between stability and exchange-rate stress regimes in Bolivia's
parallel dollar market (2024-2026): evidence from an autoregressive
Markov-switching model", SocArXiv (OSF Preprints). doi:10.31235/osf.io/jgcpt_v1

Rules (meta.json "rules"):
1. Markets: ES=F and ZN=F, each treated independently. Daily return
   r_t = close_t / close_{t-1} - 1 from back-adjusted futures prices.
2. On each session, take the last 500 sessions of returns for the market (use
   all available if at least 250 exist; otherwise stay flat).
3. Model: two-state zero-mean Gaussian mixture with Markov switching. State 0
   is calm with variance s0, state 1 is stress with variance s1 > s0.
   Transition probabilities are fixed from the paper's mean durations:
   p_cc = 1 - 1/11.25 = 0.9111 (stay calm), p_ss = 1 - 1/4.77 = 0.7904
   (stay stress).
4. Estimate s0 and s1 with 20 EM iterations on the window, using filtered
   state probabilities, with no smoothing. Initialise s0 as the variance of
   returns below the window's 75th percentile of absolute return, and s1 as
   the variance of returns above it. Floor s1 at 2 times s0.
5. Run the Hamilton filter forward over the window with the estimated
   parameters, starting from the stationary distribution. Let P_t be the
   filtered probability of stress at the current date's close.
6. One-day-ahead stress probability: q = P_t * p_ss + (1 - P_t) * (1 - p_cc).
7. Target weight for the market: 0.5 if q <= 0.5, otherwise 0 (flat). Weights
   are never negative. Gross exposure is at most 1.0. Uninvested capital stays
   in cash earning nothing.
8. Rebalance daily. Trades execute at the next session's close.
9. Expected to be flat in a market roughly 15-30% of the time, concentrated in
   high-volatility episodes.

Implementation notes
* NaN closes are dropped before computing returns. lookback = 501 rows gives
  500 returns.
* Initialisation: "below" the 75th percentile means |r| <= threshold, "above"
  means |r| > threshold; "variance" is the population variance (np.var,
  ddof=0) of each group.
* EM: the E-step is the Hamilton filter (filtered probabilities, no smoother,
  started from the stationary distribution); the M-step sets each variance to
  the probability-weighted mean of r^2 (zero-mean model). The floor
  s1 >= 2*s0 is applied after the initialisation and after every M-step.
* The filter works with log densities and normalised probabilities, so it
  cannot underflow.
* If the variances are degenerate (non-positive or non-finite), or the filter
  breaks down, the market is flat.
* The target weights are returned on every session (daily rebalance to 0.5 or
  0), as rules 7-8 state.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 500
MIN_OBS = 250
P_CC = 1.0 - 1.0 / 11.25
P_SS = 1.0 - 1.0 / 4.77
EM_ITERS = 20
INIT_QUANTILE = 0.75
S1_FLOOR_MULT = 2.0
THRESHOLD = 0.5
WEIGHT = 0.5
LOG_2PI = math.log(2.0 * math.pi)


def _hamilton_filter(r2: np.ndarray, s0: float, s1: float) -> np.ndarray | None:
    """Filtered stress probabilities P(state 1 | r_1..r_t) for each t."""
    pi_stress = (1.0 - P_CC) / ((1.0 - P_CC) + (1.0 - P_SS))
    ll0 = -0.5 * (LOG_2PI + math.log(s0) + r2 / s0)
    ll1 = -0.5 * (LOG_2PI + math.log(s1) + r2 / s1)
    out = np.empty(len(r2))
    p_prev = pi_stress  # filtered stress probability at t-1 (stationary at start)
    for i in range(len(r2)):
        pred1 = p_prev * P_SS + (1.0 - p_prev) * (1.0 - P_CC)
        pred0 = 1.0 - pred1
        a0 = math.log(pred0) + ll0[i] if pred0 > 0.0 else -math.inf
        a1 = math.log(pred1) + ll1[i] if pred1 > 0.0 else -math.inf
        m = max(a0, a1)
        if not math.isfinite(m):
            return None
        e0 = math.exp(a0 - m)
        e1 = math.exp(a1 - m)
        p_prev = e1 / (e0 + e1)
        out[i] = p_prev
    return out


def _stress_forecast(returns: np.ndarray) -> float | None:
    """One-day-ahead stress probability q, or None when degenerate."""
    absr = np.abs(returns)
    thresh = float(np.quantile(absr, INIT_QUANTILE))
    low = returns[absr <= thresh]
    high = returns[absr > thresh]
    if len(low) < 2 or len(high) < 2:
        return None
    s0 = float(np.var(low))
    s1 = float(np.var(high))
    if not (math.isfinite(s0) and math.isfinite(s1)) or s0 <= 0.0:
        return None
    s1 = max(s1, S1_FLOOR_MULT * s0)

    r2 = returns ** 2
    for _ in range(EM_ITERS):
        p = _hamilton_filter(r2, s0, s1)
        if p is None:
            return None
        w1 = float(p.sum())
        w0 = float((1.0 - p).sum())
        if w0 <= 0.0 or w1 <= 0.0:
            return None
        s0 = float(((1.0 - p) * r2).sum()) / w0
        s1 = float((p * r2).sum()) / w1
        if not (math.isfinite(s0) and math.isfinite(s1)) or s0 <= 0.0:
            return None
        s1 = max(s1, S1_FLOOR_MULT * s0)

    p = _hamilton_filter(r2, s0, s1)
    if p is None:
        return None
    p_t = float(p[-1])
    q = p_t * P_SS + (1.0 - p_t) * (1.0 - P_CC)
    return q if math.isfinite(q) else None


class Strategy(BaseStrategy):
    universe = ["ES=F", "ZN=F"]
    rebalance = "D"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            close = prices[t].dropna()
            rets = (close / close.shift(1) - 1.0).dropna().to_numpy(dtype=float)
            rets = rets[np.isfinite(rets)][-WINDOW:]
            if len(rets) < MIN_OBS:
                out[t] = 0.0
                continue
            q = _stress_forecast(rets)
            out[t] = WEIGHT if (q is not None and q <= THRESHOLD) else 0.0
        return out
