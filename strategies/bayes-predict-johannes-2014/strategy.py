"""Bayesian yield-and-volatility market timing.

Paper: Johannes, M. S., Korteweg, A. G. and Polson, N. (2014), "Sequential
Learning, Predictability, and Optimal Portfolio Returns", The Journal of
Finance. doi:10.1111/jofi.12121

Rules (meta.json "rules"):
1. Decide on the last session of each month t, using only data up to and
   including that session. Month-end prices are the last close of each calendar
   month in the history window, the current session included. Forward-fill
   missing values of ^GSPC and ^IRX.
2. Monthly excess return of SPY for month s:
   y_s = SPY_s / SPY_(s-1) - 1 - IRX_(s-1) / 1200, where IRX is the ^IRX close
   in percent at the previous month-end.
3. Dividend yield at month-end s (needs 12 earlier month-ends):
   DY_s = (SPY_s / SPY_(s-12)) / (GSPC_s / GSPC_(s-12)) - 1 + 0.0009, where
   0.0009 adds back the fund's expense ratio. Floor DY_s at 0.005. The
   predictor is x_s = ln(DY_s).
4. Time-varying volatility: from SPY daily simple returns r_d, run
   v_d = 0.94 * v_(d-1) + 0.06 * r_d^2, seeded with the mean of the squares of
   the first 60 daily returns in the window. The monthly return variance at
   month-end s is h_s = 21 * v on that day.
5. Let xbar be the mean of all x_s available in the window up to t. The model is
   y_(s+1) = a + b * (x_s - xbar) + e_(s+1), with Var(e_(s+1)) = h_s.
6. Priors are independent normals: a has mean 0.005 and standard deviation 0.003
   (monthly), and b has mean 0.01 and standard deviation 0.01.
7. Posterior from all pairs (x_s, y_(s+1)) with s+1 <= t. With
   z_s = [1, x_s - xbar], m0 the prior mean and V0 the diagonal prior
   covariance: V = inverse(inverse(V0) + sum of z_s z_s' / h_s), and
   m = V * (inverse(V0) * m0 + sum of z_s * y_(s+1) / h_s).
8. Forecast for the next month: z_t = [1, x_t - xbar], mu = z_t' m, and
   predictive variance S2 = h_t + z_t' V z_t, which includes estimation risk.
9. Target SPY weight w = mu / (4 * S2), that is, a relative risk aversion of 4.
   Clip w to the range [-1, 2]. ^GSPC and ^IRX always have weight 0. Capital not
   in SPY stays in cash.
10. If x_t cannot be computed (fewer than 13 month-ends in the window), hold no
    position. The position is expected to be long most of the time, with its size
    varying mainly with volatility. It is short only when the forecast turns
    negative, which should be rare.

Implementation notes
* lookback = 700 sessions (the "about 700" window of meta.replication).
* The EWMA recursion runs over every daily return in the window, starting from
  the seed, and is then sampled at month-ends.
* A ^IRX month-end value still missing after forward-filling counts as 0.
  Negative values are used as they are.
* With no (x_s, y_(s+1)) pair the posterior equals the prior.
* The engine's one forced initial decision is not a month-end; there the latest
  close stands in for the current month-end.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

YIELD_MONTHS = 12
EXPENSE_RATIO = 0.0009
YIELD_FLOOR = 0.005
EWMA_DECAY = 0.94
SEED_DAYS = 60
DAYS_PER_MONTH = 21
PRIOR_MEAN = (0.005, 0.01)
PRIOR_STD = (0.003, 0.01)
RISK_AVERSION = 4.0
MIN_WEIGHT = -1.0
MAX_WEIGHT = 2.0


class Strategy(BaseStrategy):
    universe = ["SPY", "^GSPC", "^IRX"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {"SPY": 0.0, "^GSPC": 0.0, "^IRX": 0.0}

        filled = prices.assign(**{"^GSPC": prices["^GSPC"].ffill(), "^IRX": prices["^IRX"].ffill()})
        months = filled.index.to_period("M")
        month_end = filled.groupby(months).last()
        spy = month_end["SPY"]
        gspc = month_end["^GSPC"]
        irx = month_end["^IRX"].fillna(0.0)

        # Excess return and dividend-yield predictor at each month-end.
        y = spy / spy.shift(1) - 1.0 - irx.shift(1) / 1200.0
        total = spy / spy.shift(YIELD_MONTHS)
        price_only = gspc / gspc.shift(YIELD_MONTHS)
        dividend_yield = total / price_only - 1.0 + EXPENSE_RATIO
        x = np.log(dividend_yield.clip(lower=YIELD_FLOOR))
        if not math.isfinite(float(x.iloc[-1])):
            return flat

        # Monthly variance from the daily EWMA, sampled at month-ends.
        daily = prices["SPY"].pct_change().dropna()
        squared = daily.to_numpy() ** 2
        v = float(squared[:SEED_DAYS].mean())
        path = np.empty(len(squared))
        for i, r2 in enumerate(squared):
            v = EWMA_DECAY * v + (1.0 - EWMA_DECAY) * float(r2)
            path[i] = v
        variance = pd.Series(path, index=daily.index)
        h = DAYS_PER_MONTH * variance.groupby(daily.index.to_period("M")).last()
        h = h.reindex(month_end.index)

        # Weighted Bayesian regression of next month's return on the centred yield.
        xbar = float(x.dropna().mean())
        y_next = y.shift(-1)
        pairs = x.notna() & y_next.notna() & (h > 0.0)
        z = np.column_stack([np.ones(int(pairs.sum())), x[pairs].to_numpy() - xbar])
        inv_h = 1.0 / h[pairs].to_numpy()
        target = y_next[pairs].to_numpy()

        prior_mean = np.array(PRIOR_MEAN)
        prior_precision = np.diag(1.0 / np.array(PRIOR_STD) ** 2)
        cov = np.linalg.inv(prior_precision + z.T @ (z * inv_h[:, None]))
        mean = cov @ (prior_precision @ prior_mean + z.T @ (target * inv_h))

        # Forecast and position size.
        z_t = np.array([1.0, float(x.iloc[-1]) - xbar])
        mu = float(z_t @ mean)
        s2 = float(h.iloc[-1]) + float(z_t @ cov @ z_t)
        if not (math.isfinite(mu) and math.isfinite(s2) and s2 > 0.0):
            return flat
        weight = min(max(mu / (RISK_AVERSION * s2), MIN_WEIGHT), MAX_WEIGHT)
        return {"SPY": float(weight), "^GSPC": 0.0, "^IRX": 0.0}
