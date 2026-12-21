"""Value-growth price spread proxy for market timing.

Paper: Kelly, B. and Pruitt, S. (2013), "Market Expectations in the
Cross-Section of Present Values", Journal of Finance 68(5), 1721-1756.
doi:10.1111/jofi.12060

Rules (meta.json "rules"):
1. At each month-end, take the last ~500 sessions of adjusted closes for IWD
   and IWF (use all available if fewer than 400).
2. Compute the log ratio r_t = ln(IWD_t / IWF_t) over that window.
3. Compute z = (r_today - mean(r over window)) / std(r over window).
4. If z < 0 (value cheap relative to its own history, wide value spread), set
   SPY weight to 1.0. Otherwise set SPY weight to 0 (cash, no interest).
5. IWD and IWF always have weight 0. Expected to be out of the market roughly
   40-50% of the time.
6. Weights are held until the next month-end.

Implementation notes
* The window is the last 500 sessions (lookback = 500), ending at and
  including the decision date, so only closes up to the decision date are used.
* Rule 1 says to use all available sessions if there are fewer than 400. The
  extraction notes instead say to hold cash in that case. We follow the rules
  and use whatever is available. IWD and IWF trade from 2000, so the engine
  always provides the full 500-session window and the two readings never
  differ in practice.
* std is the sample standard deviation (ddof=1), used consistently. If the
  std is zero or not finite, or z cannot be computed, SPY is held at 0 (cash).
* The engine's forced first decision is not a month-end. There, the latest
  close stands in for the month-end close.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 500
THRESHOLD = 0.0
SPY_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "IWD", "IWF"]
    rebalance = "M"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {"SPY": 0.0, "IWD": 0.0, "IWF": 0.0}
        window = prices[["IWD", "IWF"]].iloc[-WINDOW:].dropna()
        window = window[(window["IWD"] > 0) & (window["IWF"] > 0)]
        if len(window) < 2:
            return flat
        r = np.log(window["IWD"] / window["IWF"])
        std = float(r.std(ddof=1))
        if not math.isfinite(std) or std <= 0.0:
            return flat
        z = (float(r.iloc[-1]) - float(r.mean())) / std
        if not math.isfinite(z):
            return flat
        spy = SPY_WEIGHT if z < THRESHOLD else 0.0
        return {"SPY": spy, "IWD": 0.0, "IWF": 0.0}
