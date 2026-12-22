"""Factor timing with an ETF spread valuation proxy.

Paper: Haddad, V., Kozak, S. and Santosh, S. (2020), "Factor Timing",
Review of Financial Studies. doi:10.1093/rfs/hhaa017

Rules (meta.json "rules"):
1. Define five spreads (long leg / short leg): size = IWM / SPY, value =
   IWD / IWF, momentum = MTUM / SPY, lowvol = USMV / SPY, quality = QUAL / SPY.
2. At each month-end, for each spread compute the log ratio
   r_t = ln(P_long / P_short) from daily adjusted closes over the last 500
   sessions.
3. Compute z = (r_now - mean(r over the 500 sessions)) / std(r over the 500
   sessions).
4. The timing signal is s = clip(-z, -1, 1). A relatively cheap spread (z < 0)
   gives a positive s, meaning long the long leg and short the short leg. A
   relatively rich spread gives a negative s, meaning the reverse.
5. Each spread's weight is 0.2 * s on its long leg and -0.2 * s on its short
   leg. Add up weights per ticker across spreads. Gross exposure is at most
   2.0 (each spread contributes at most 0.4).
6. Hold the targets until the next month-end. No cash yield. If a ticker has
   fewer than 500 sessions of history, set that spread's weight to 0.

Implementation notes
* The 500-session window includes the decision date; r_now is its last value.
* std is the pandas sample standard deviation (ddof=1). If it is 0 or NaN the
  spread's signal is 0.
* A spread whose legs do not both have 500 priced sessions in the window gets
  weight 0.
* Gross exposure is at most 2.0 by construction; if floating-point rounding
  pushes the sum of absolute weights a hair above 2.0, the weights are scaled
  down to exactly 2.0 (a numerical guard only, not a rule).
* The engine's forced first decision is not a month-end; the latest close is
  used there just the same.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 500
SCALE = 0.2
CLIP = 1.0
MAX_GROSS = 2.0
SPREADS = [
    ("IWM", "SPY"),   # size
    ("IWD", "IWF"),   # value
    ("MTUM", "SPY"),  # momentum
    ("USMV", "SPY"),  # low volatility
    ("QUAL", "SPY"),  # quality
]


class Strategy(BaseStrategy):
    universe = ["SPY", "IWM", "IWD", "IWF", "MTUM", "USMV", "QUAL"]
    rebalance = "M"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices.iloc[-WINDOW:]
        w = {t: 0.0 for t in self.universe}
        for long_leg, short_leg in SPREADS:
            pair = window[[long_leg, short_leg]].dropna()
            if len(pair) < WINDOW or (pair <= 0).to_numpy().any():
                continue
            r = np.log(pair[long_leg] / pair[short_leg])
            std = float(r.std())
            if not math.isfinite(std) or std <= 0.0:
                continue
            z = (float(r.iloc[-1]) - float(r.mean())) / std
            if not math.isfinite(z):
                continue
            s = max(-CLIP, min(CLIP, -z))
            w[long_leg] += SCALE * s
            w[short_leg] -= SCALE * s
        gross = sum(abs(v) for v in w.values())
        if gross > MAX_GROSS:
            w = {t: v * MAX_GROSS / gross for t, v in w.items()}
        return {t: float(v) for t, v in w.items()}
