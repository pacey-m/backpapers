"""Worst-case correlation allocation between equity and Treasury futures.

Paper: Fouque, J.-P., Pun, C. S. and Wong, H. Y. (2016), "Portfolio Optimization
with Ambiguous Correlation and Stochastic Volatilities", SIAM Journal on Control
and Optimization. doi:10.1137/15m1032533

Rules (meta.json "rules"):
1. At each month-end, compute daily simple returns of ES=F and ZN=F (futures
   returns, so already in excess of the risk-free rate). If fewer than 505
   sessions of prices for both are available, hold nothing.
2. Expected return of each asset, mu_i: the mean of its last 252 daily returns
   times 252.
3. Effective (long-run average) volatility of each asset, sigma_i: the square
   root of 252 times the mean of the squared, demeaned daily returns over the
   last 252 sessions.
4. Sharpe ratio of each asset: s_i = mu_i / sigma_i.
5. Correlation range: compute the 63-session rolling correlation of the two daily
   return series, and take its minimum (rho_low) and maximum (rho_high) over the
   last 441 rolling values, which together use the last 503 daily returns. Clip
   both to [-0.95, 0.95].
6. Worst-case correlation: let r be the Sharpe ratio with the smaller absolute
   value divided by the one with the larger absolute value (so r is between -1
   and 1; r = 0 if both are zero). Set rho = r clipped to [rho_low, rho_high].
7. Optimal weights with relative risk aversion gamma = 5:
   w1 = (s1 - rho*s2) / (gamma * sigma1 * (1 - rho^2)) and
   w2 = (s2 - rho*s1) / (gamma * sigma2 * (1 - rho^2)). If |r| = 1 lies inside
   the range, clipping rho to [-0.95, 0.95] keeps the formula defined.
8. Weights are notional exposure as a fraction of NAV and may be negative. If
   |w1| + |w2| exceeds 2, scale both down proportionally so the sum of absolute
   values equals 2.
9. Hold the weights until the next month-end.

Implementation notes
* Asset 1 is ES=F and asset 2 is ZN=F.
* Dates where either price is missing are dropped before computing returns.
* The 505-session minimum is applied as written, although 504 prices would be
  enough for the 503 returns used. lookback = 520 leaves a small margin for
  dropped dates.
* If either sigma is zero or any input is not finite, both weights are zero.
* The engine's forced initial decision (not a month-end) uses the same formulas.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

EQUITY = "ES=F"
BOND = "ZN=F"
MIN_SESSIONS = 505
ESTIMATION_WINDOW = 252
CORR_WINDOW = 63
CORR_VALUES = 441
CORR_RETURNS = CORR_WINDOW + CORR_VALUES - 1  # 503
CORR_BOUND = 0.95
GAMMA = 5.0
ANNUALISATION = 252.0
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = ["ES=F", "ZN=F"]
    rebalance = "M"
    lookback = 520

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {EQUITY: 0.0, BOND: 0.0}

        both = prices[[EQUITY, BOND]].dropna()
        if len(both) < MIN_SESSIONS:
            return flat
        returns = both.pct_change().iloc[1:]

        recent = returns.iloc[-ESTIMATION_WINDOW:]
        mean = recent.mean()
        mu = mean * ANNUALISATION
        sigma = np.sqrt(((recent - mean) ** 2).mean() * ANNUALISATION)

        mu1, mu2 = float(mu[EQUITY]), float(mu[BOND])
        sigma1, sigma2 = float(sigma[EQUITY]), float(sigma[BOND])
        if not all(math.isfinite(x) for x in (mu1, mu2, sigma1, sigma2)):
            return flat
        if sigma1 <= 0.0 or sigma2 <= 0.0:
            return flat
        s1 = mu1 / sigma1
        s2 = mu2 / sigma2

        window = returns.iloc[-CORR_RETURNS:]
        rolling = window[EQUITY].rolling(CORR_WINDOW).corr(window[BOND])
        values = rolling.iloc[-CORR_VALUES:].to_numpy()
        if not np.isfinite(values).all():
            return flat
        rho_low = min(max(float(values.min()), -CORR_BOUND), CORR_BOUND)
        rho_high = min(max(float(values.max()), -CORR_BOUND), CORR_BOUND)

        smaller, larger = (s1, s2) if abs(s1) <= abs(s2) else (s2, s1)
        ratio = smaller / larger if larger != 0.0 else 0.0
        rho = min(max(ratio, rho_low), rho_high)

        denom = GAMMA * (1.0 - rho ** 2)
        w1 = (s1 - rho * s2) / (denom * sigma1)
        w2 = (s2 - rho * s1) / (denom * sigma2)
        if not (math.isfinite(w1) and math.isfinite(w2)):
            return flat

        gross = abs(w1) + abs(w2)
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross
            w1 *= scale
            w2 *= scale
        return {EQUITY: float(w1), BOND: float(w2)}
