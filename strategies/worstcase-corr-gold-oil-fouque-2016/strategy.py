"""Worst-case correlation long/short allocation in gold and crude oil futures.

Paper: Fouque, J.-P., Pun, C. S. and Wong, H. Y. (2016), "Portfolio Optimization
with Ambiguous Correlation and Stochastic Volatilities", SIAM Journal on Control
and Optimization. doi:10.1137/15m1032533

Rules (meta.json "rules"):
1. Rebalance at the last session of each month using daily closes of GC=F and
   CL=F up to and including that date. Daily returns are simple close-to-close
   returns of the back-adjusted futures series, using only sessions on which
   both have a price.
2. For each market i, set mu_i to 252 times the mean daily return over the last
   252 returns, and sigma_i to the sample standard deviation of those same 252
   returns times the square root of 252. Its Sharpe ratio is
   theta_i = mu_i / sigma_i.
3. Build the range of plausible correlations: compute the correlation of the two
   return series over a rolling 63-return window, for the windows ending on each
   of the last 504 sessions (566 returns are needed). rho_low is the smallest of
   these values and rho_high the largest. Clip both to [-0.95, 0.95].
4. Let a be the market with the larger absolute Sharpe ratio (gold if tied) and
   b the other. Compute r = theta_b / theta_a. The worst-case correlation rho*
   is r limited to the interval [rho_low, rho_high].
5. Set the weights with relative risk aversion gamma = 4:
   w_a = (theta_a - rho* x theta_b) / (gamma x (1 - rho*^2) x sigma_a) and
   w_b = (theta_b - rho* x theta_a) / (gamma x (1 - rho*^2) x sigma_b).
   If r lies inside [rho_low, rho_high], then w_b = 0 and
   w_a = theta_a / (gamma x sigma_a).
6. Weights are notional exposure as a fraction of NAV and may be positive (long)
   or negative (short). If |w_gold| + |w_oil| exceeds 2, scale both down
   proportionally so the sum equals 2.
7. If there are fewer than 566 joint returns, or theta_a is zero, or a
   volatility is zero, hold no position.

Implementation notes
* Sessions without both prices are dropped before returns are computed, and any
  non-finite return row is dropped before the trailing windows are taken.
* Non-finite rolling correlations are ignored; if none is left, hold nothing.
* The engine's one forced initial decision is not a month-end; the same rules
  are applied to the data up to that date.
* lookback = 600 sessions leaves a margin over the 567 prices needed.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

GOLD = "GC=F"
OIL = "CL=F"
RETURN_WINDOW = 252
CORR_WINDOW = 63
CORR_COUNT = 504
MIN_RETURNS = CORR_WINDOW + CORR_COUNT - 1
RHO_LIMIT = 0.95
GAMMA = 4.0
ANNUAL = 252.0
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = [GOLD, OIL]
    rebalance = "M"
    lookback = 600

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {GOLD: 0.0, OIL: 0.0}

        joint = prices[[GOLD, OIL]].dropna()
        returns = joint / joint.shift(1) - 1.0
        returns = returns.replace([np.inf, -np.inf], np.nan).dropna()
        if len(returns) < MIN_RETURNS:
            return flat

        recent = returns.iloc[-RETURN_WINDOW:]
        mu = recent.mean() * ANNUAL
        sigma = recent.std(ddof=1) * math.sqrt(ANNUAL)
        if not (sigma[GOLD] > 0.0 and sigma[OIL] > 0.0):
            return flat
        theta = {t: float(mu[t] / sigma[t]) for t in self.universe}

        window = returns.iloc[-MIN_RETURNS:]
        corr = window[GOLD].rolling(CORR_WINDOW).corr(window[OIL])
        corr = corr.iloc[-CORR_COUNT:].replace([np.inf, -np.inf], np.nan).dropna()
        if corr.empty:
            return flat
        rho_low = min(max(float(corr.min()), -RHO_LIMIT), RHO_LIMIT)
        rho_high = min(max(float(corr.max()), -RHO_LIMIT), RHO_LIMIT)

        a, b = (GOLD, OIL) if abs(theta[GOLD]) >= abs(theta[OIL]) else (OIL, GOLD)
        if theta[a] == 0.0:
            return flat
        ratio = theta[b] / theta[a]

        if rho_low <= ratio <= rho_high:
            w_a = theta[a] / (GAMMA * float(sigma[a]))
            w_b = 0.0
        else:
            rho = min(max(ratio, rho_low), rho_high)
            denom = GAMMA * (1.0 - rho ** 2)
            w_a = (theta[a] - rho * theta[b]) / (denom * float(sigma[a]))
            w_b = (theta[b] - rho * theta[a]) / (denom * float(sigma[b]))

        gross = abs(w_a) + abs(w_b)
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross
            w_a *= scale
            w_b *= scale

        target = {a: float(w_a), b: float(w_b)}
        return {GOLD: target[GOLD], OIL: target[OIL]}
