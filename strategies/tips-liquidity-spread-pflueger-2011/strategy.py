"""TIPS vs nominal Treasury liquidity-premium spread.

Paper: Pflueger, C. E. and Viceira, L. M. (2011), "An Empirical Decomposition
of Risk and Liquidity in Nominal and Inflation-Indexed Government Bonds"
(working paper).

Rules (meta.json "rules"):
1. At each month-end, compute the log price ratio
   r = ln(TIP adjusted close / IEF adjusted close) for the last 500 sessions.
2. Compute z = (r today - mean of r over those 500 sessions) / standard
   deviation of r over those 500 sessions.
3. Set the spread exposure s = clip(-z / 2, -1, 1). A negative z means TIPS are
   cheap, so s is positive.
4. Target weights: TIP = +0.5 * s, IEF = -0.5 * s. Gross exposure is at most 1,
   and the rest is in cash.
5. Hold until the next month-end. The strategy is expected to be nearly flat
   only when |z| is near 0.

Implementation notes
* The 500-session window includes the decision date, so lookback = 500.
* The standard deviation is the sample standard deviation (ddof=1).
* If fewer than 500 complete sessions are available, any ratio is non-finite,
  or the standard deviation is zero, the strategy holds no position (flat).
* The engine's forced first decision (not a month-end) applies the same rule
  to the latest close.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 500
Z_SCALE = 2.0
MAX_SPREAD = 1.0
LEG = 0.5


class Strategy(BaseStrategy):
    universe = ["TIP", "IEF"]
    rebalance = "M"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {"TIP": 0.0, "IEF": 0.0}
        window = prices[["TIP", "IEF"]].iloc[-WINDOW:]
        if len(window) < WINDOW or window.isna().to_numpy().any():
            return flat
        tip = window["TIP"].to_numpy(dtype=float)
        ief = window["IEF"].to_numpy(dtype=float)
        if (tip <= 0.0).any() or (ief <= 0.0).any():
            return flat
        r = np.log(tip / ief)
        sd = float(np.std(r, ddof=1))
        if not math.isfinite(sd) or sd <= 0.0:
            return flat
        z = (float(r[-1]) - float(np.mean(r))) / sd
        if not math.isfinite(z):
            return flat
        s = min(max(-z / Z_SCALE, -MAX_SPREAD), MAX_SPREAD)
        return {"TIP": float(LEG * s), "IEF": float(-LEG * s)}
