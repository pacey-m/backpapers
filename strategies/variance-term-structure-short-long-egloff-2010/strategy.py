"""Short short-term variance, long mid-term variance, short index.

Paper: Egloff, D., Leippold, M. and Wu, L. (2010), "The Term Structure of
Variance Swap Rates and Optimal Variance Swap Investments", Journal of
Financial and Quantitative Analysis. doi:10.1017/s0022109010000463

Rules (meta.json "rules"):
1. Instruments: VXX (short-term VIX futures), VIXM (mid-term VIX futures), SPY.
2. On the last session of each week, set target weights to fixed values:
   VXX = -0.40, VIXM = +0.40, SPY = -0.20. Gross exposure is 1.0.
3. The weights are the same on every rebalance, so the weekly trades only
   restore drifted weights. Cash earns nothing.
4. The first decision is made once both VXX and VIXM have prices (from about
   late 2011). Before that, hold no position.

Implementation notes
* rebalance = "W": the engine calls ``weights`` on the last session of each
  week (plus its one forced initial decision before reporting starts), and the
  same fixed weights are returned every time, so each weekly trade only
  restores drifted weights.
* Rule 4: if VXX or VIXM lacks a valid (finite, positive) price on the decision
  date, all weights are 0 (no position). The engine normally guarantees prices
  from the start of the backtest, so this is a safeguard; the backtest starts
  around 2018 as usual.
* No signal is computed, so lookback is kept small.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TARGET = {"VXX": -0.40, "VIXM": 0.40, "SPY": -0.20}
REQUIRED = ("VXX", "VIXM")


class Strategy(BaseStrategy):
    universe = ["VXX", "VIXM", "SPY"]
    rebalance = "W"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        last = prices.iloc[-1]
        for t in REQUIRED:
            if t not in prices.columns:
                return {k: 0.0 for k in self.universe}
            p = float(last[t])
            if not math.isfinite(p) or p <= 0.0:
                return {k: 0.0 for k in self.universe}
        return {t: float(w) for t, w in TARGET.items()}
