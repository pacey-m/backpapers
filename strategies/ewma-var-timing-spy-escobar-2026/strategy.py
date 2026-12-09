"""Variance-forecast timing of an equity index versus cash (EWMA variance).

Paper: Escobar-Anel, M. (2026), "When Does Stochastic Volatility Matter for
Portfolio Choice? Volatility Information, Risk Premia, and the Value of Simple
Policies", Investment 1(1). doi:10.3390/investment1010004

Rules (meta.json "rules"):
1. Compute SPY daily simple returns from adjusted closes.
2. Variance forecast: a RiskMetrics exponentially weighted moving average of
   squared daily returns with decay 0.94. Start it at the mean squared return
   of the first 60 returns in the available window, then update it recursively
   through the decision date: v_t = 0.94 * v_{t-1} + 0.06 * r_t^2.
3. Reference variance: the mean of the EWMA variance series over the trailing
   504 sessions up to the decision date, or over all available sessions if fewer.
4. At the last session of each week, set the SPY weight to
   min(2.0, reference variance / current EWMA variance forecast).
5. The weight is never negative. Any remaining capital is held as uninvested
   cash, which earns nothing.
6. The weight is held unchanged until the next weekly rebalance.

Implementation notes
* The window is the full ``lookback`` (700 sessions, 699 returns). The EWMA
  series starts at the 60th return with the mean of the first 60 squared
  returns; each later return updates it with the recursion. The "current
  forecast" is the value at the decision date (it includes that day's return).
* The reference variance is the mean of the last 504 values of that EWMA
  series (all of them if fewer exist).
* If fewer than 60 returns are available, the weight is 1.0. The current
  variance is floored at 1e-10 to avoid division by zero.
* Weekly rebalancing ("W") is done by the engine; holdings drift in between.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

DECAY = 0.94
INIT_RETURNS = 60
REF_WINDOW = 504
MAX_WEIGHT = 2.0
VAR_FLOOR = 1e-10


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "W"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        returns = prices["SPY"].pct_change().dropna().to_numpy(dtype=float)
        if len(returns) < INIT_RETURNS:
            return {"SPY": 1.0}

        sq = returns ** 2
        ewma = np.empty(len(sq) - INIT_RETURNS + 1)
        ewma[0] = sq[:INIT_RETURNS].mean()
        for i, r2 in enumerate(sq[INIT_RETURNS:], start=1):
            ewma[i] = DECAY * ewma[i - 1] + (1.0 - DECAY) * r2

        reference = float(ewma[-REF_WINDOW:].mean())
        current = max(float(ewma[-1]), VAR_FLOOR)
        weight = min(MAX_WEIGHT, max(0.0, reference / current))
        if not np.isfinite(weight):
            weight = 1.0
        return {"SPY": float(weight)}
