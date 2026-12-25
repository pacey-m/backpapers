"""Minimum Range-VaR payoff replication on a multi-asset basket.

Paper: Mi, H., Pan, Y. and Xu, Z. Q. (2026), "Dynamic portfolio selection under
range value-at-risk with logarithmic returns", arXiv:2610.26919.

Rules (meta.json "rules"):
1. Parameters, fixed: horizon T = 1 year of 252 sessions, RVaR interval
   alpha = 0.05 to beta = 0.55, weight on expected log return lambda = 0 (pure
   minimum RVaR), market price of risk theta = 0.4, interest rate r = 0,
   standard normal quantile z = 1.644854 (the 95% point).
2. A new investment cycle starts at the last session of each calendar year. That
   session is day n = 0 of the next cycle; n then counts the sessions elapsed
   since it. The first cycle used starts at the last session of 2017.
3. At the start of a cycle, take the daily simple returns of SPY, TLT, GLD and
   DBC over the 252 sessions ending on the start date. Compute each asset's
   annualised volatility (daily standard deviation times the square root of 252)
   and the 4x4 correlation matrix C.
4. Build the basket q = D^-1 C^-1 1 / sqrt(1' C^-1 1), where D is the diagonal
   matrix of annualised volatilities and 1 is a vector of ones. This is the
   growth-optimal direction if all four assets have the same Sharpe ratio,
   scaled to 1 (100%) annualised volatility. Keep q unchanged for the whole
   cycle. Individual entries may be negative (short).
5. On each session, compute Z = the sum, over the sessions after the cycle start
   up to and including today, of the daily basket returns (the sum of q_i times
   the simple return of asset i). Z = 0 on the start date.
6. Remaining time: tau = max(1 - n/252, 5/252).
7. Compute d2 = (Z + z*sqrt(T) - theta*T) / sqrt(tau), that is
   d2 = (Z + 1.244854) / sqrt(tau).
8. Basket exposure h = phi(d2) / (Phi(d2) * sqrt(tau)), where phi is the standard
   normal density and Phi its cumulative distribution. h is the annualised
   volatility the position would have under the cycle-start covariance; it is
   about 0.21 at the start of a cycle.
9. Target weights are w_i = h * q_i. If the sum of absolute weights exceeds 2,
   scale all weights down proportionally so it equals 2.
10. Rebalance to the target weights every session. The capital not invested stays
    in cash.
11. Expected behaviour: the position is never exactly zero, but it becomes very
    small after good performance, especially late in the year, and becomes large
    (up to the cap) after a large loss.

Implementation notes
* The function is stateless: the cycle start, q and Z are recomputed from the
  price window on every call.
* The decision date is a cycle start if it is the last session of December
  (ctx.is_month_end, from the published calendar). Otherwise the start is the
  last row of an earlier calendar year.
* Before the first cycle start (the last session of 2017) nothing is held.
* The standard deviation is the sample one (ddof = 1).
* For d2 < -30 the ratio phi/Phi uses its asymptote -d2 - 1/d2.
* lookback = 520 sessions covers a full cycle (up to 253 sessions) plus the 253
  prices needed for the estimate at its start.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

YEAR = 252
HORIZON = 1.0
THETA = 0.4
Z_QUANTILE = 1.644854
MIN_TAU = 5.0 / YEAR
MAX_GROSS = 2.0
FIRST_START_YEAR = 2017
TAIL_SWITCH = -30.0


class Strategy(BaseStrategy):
    universe = ["SPY", "TLT", "GLD", "DBC"]
    rebalance = "D"
    lookback = 520

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        data = prices[self.universe]

        # Position of the current cycle's start date in the window.
        if ctx.is_month_end and ctx.date.month == 12:
            start = len(data) - 1
        else:
            start = int((data.index.year < ctx.date.year).sum()) - 1
        if start < YEAR or data.index[start].year < FIRST_START_YEAR:
            return flat

        # Basket, estimated on the 252 returns ending on the start date.
        estimation = data.iloc[start - YEAR : start + 1].pct_change().iloc[1:]
        vol = estimation.std().to_numpy() * math.sqrt(YEAR)
        if not np.all(np.isfinite(vol)) or np.any(vol <= 0.0):
            return flat
        corr = estimation.corr().to_numpy()
        ones = np.ones(len(self.universe))
        inv_corr_ones = np.linalg.solve(corr, ones)
        q = inv_corr_ones / vol / math.sqrt(float(ones @ inv_corr_ones))

        # Cumulative basket return and time left in the cycle.
        since_start = data.iloc[start:].pct_change().iloc[1:]
        z_sum = float((since_start.to_numpy() @ q).sum())
        n = len(data) - 1 - start
        tau = max(1.0 - n / YEAR, MIN_TAU)

        d2 = (z_sum + Z_QUANTILE * math.sqrt(HORIZON) - THETA * HORIZON) / math.sqrt(tau)
        if d2 < TAIL_SWITCH:
            ratio = -d2 - 1.0 / d2
        else:
            density = math.exp(-0.5 * d2 * d2) / math.sqrt(2.0 * math.pi)
            cdf = 0.5 * math.erfc(-d2 / math.sqrt(2.0))
            ratio = density / cdf
        exposure = ratio / math.sqrt(tau)

        target = exposure * q
        gross = float(np.abs(target).sum())
        if not math.isfinite(gross):
            return flat
        if gross > MAX_GROSS:
            target = target * (MAX_GROSS / gross)
        return {t: float(w) for t, w in zip(self.universe, target)}
