"""Time-consistent mean-variance timing with a mean-reverting price of risk.

Paper: Basak, S. and Chabakauri, G. (2010), "Dynamic Mean-Variance Asset
Allocation", Review of Financial Studies. doi:10.1093/rfs/hhq028

Rules (meta.json "rules"):
1. Decide on the last session of each month. Take the month-end adjusted closes
   of SPY and the month-end values of ^IRX from the available history. Use the
   last 30 monthly returns (31 month-ends, including the current one). If fewer
   than 24 monthly returns are available, hold nothing.
2. Excess return of month t: R_t = P_t / P_(t-1) - 1 - y_(t-1) / 1200, where
   y_(t-1) is the ^IRX level (in percent per year) at the previous month-end.
3. Fixed monthly parameters: stock volatility sigma = 0.0436, long-run price of
   risk Xbar = 0.0788, speed of mean reversion lambda = 0.0226, volatility of
   the price of risk nu = 0.015, correlation between return shocks and
   price-of-risk shocks = -1.
4. Filter the price of risk X through the window. Start with X = Xbar at the
   first month-end of the window. For each following month compute the return
   surprise e_t = (R_t - sigma * X_(t-1)) / sigma, then
   X_t = X_(t-1) + lambda * (Xbar - X_(t-1)) - nu * e_t. The last value is the
   current X.
5. Hedging term over a constant horizon of tau = 12 months: let
   k = lambda - nu (= 0.0076) and a = lambda * Xbar / k. Compute
   D = 2 * [ a * (1 - exp(-k*tau)) / k
             + (X - a) * (1 - exp(-2*k*tau)) / (2*k) ].
6. SPY weight w = (X + nu * D) / (gamma * sigma), with risk aversion gamma = 3.
   The part X / (gamma * sigma) is the myopic demand and nu * D / (gamma * sigma)
   is the hedging demand.
7. Clip w to the range [-1.0, 1.5]. A negative value is a short position in SPY.
   The rest of the capital is uninvested cash (or borrowed, if w > 1). The
   weight of ^IRX is always 0.
8. The position is expected to be long most of the time with a size that varies
   widely, and short only occasionally, after long runs of strong returns have
   pushed X below about zero.

Implementation notes
* Month-end values are the last close of each calendar month in the window,
  after forward-filling missing days. The decision date's close is the current
  month-end. (At the engine's one forced initial decision, which is not a
  month-end, the latest close stands in for it.)
* ^IRX is a yield level: it is used only as the risk-free rate, never to
  compute returns, and its target weight is 0.
* With fewer than 30 but at least 24 returns, all of them are used.
* The filter is recomputed from scratch at every decision (no stored state).
* Rule 8 describes the expected behaviour and adds no constraint.
* lookback = 680 sessions always contains at least 31 month-ends once that much
  history exists.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

STOCK = "SPY"
RATE = "^IRX"

N_RETURNS = 30
MIN_RETURNS = 24

SIGMA = 0.0436
X_BAR = 0.0788
LAMBDA = 0.0226
NU = 0.015
TAU = 12.0
GAMMA = 3.0

MIN_WEIGHT = -1.0
MAX_WEIGHT = 1.5


class Strategy(BaseStrategy):
    universe = ["SPY", "^IRX"]
    rebalance = "M"
    lookback = 680

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        filled = prices[[STOCK, RATE]].ffill()
        month_end = filled.groupby(filled.index.to_period("M")).last().dropna()
        month_end = month_end.iloc[-(N_RETURNS + 1):]
        if len(month_end) - 1 < MIN_RETURNS:
            return {STOCK: 0.0, RATE: 0.0}

        stock = month_end[STOCK].to_numpy(dtype=float)
        rate = month_end[RATE].to_numpy(dtype=float)
        excess = stock[1:] / stock[:-1] - 1.0 - rate[:-1] / 1200.0

        x = X_BAR
        for ret in excess:
            surprise = (float(ret) - SIGMA * x) / SIGMA
            x = x + LAMBDA * (X_BAR - x) - NU * surprise

        k = LAMBDA - NU
        a = LAMBDA * X_BAR / k
        hedge = 2.0 * (
            a * (1.0 - math.exp(-k * TAU)) / k
            + (x - a) * (1.0 - math.exp(-2.0 * k * TAU)) / (2.0 * k)
        )
        weight = (x + NU * hedge) / (GAMMA * SIGMA)
        if not math.isfinite(weight):
            return {STOCK: 0.0, RATE: 0.0}

        weight = min(max(weight, MIN_WEIGHT), MAX_WEIGHT)
        return {STOCK: float(weight), RATE: 0.0}
