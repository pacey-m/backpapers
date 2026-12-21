"""Cross-asset futures cross-sectional 12-1 momentum.

Paper: Vayanos, D. and Woolley, P. (2013), "An Institutional Theory of Momentum
and Reversal", Review of Financial Studies 26(5), 1087-1145.
doi:10.1093/rfs/hht014

Rules (meta.json "rules"):
1. Universe: the 29 futures listed in instruments, each as the front contract
   (back-adjusted series). Decide at the last NYSE session of each month.
2. Signal: for each future compute the cumulative return from the close 252
   sessions before the decision date to the close 21 sessions before it (12-1
   momentum), using the product of daily returns from the adjusted series
   rather than price levels. Skip any future with fewer than 253 sessions of
   history.
3. Rank the available futures by signal. With n available futures, let
   k = floor(n/3). Go long the top k and short the bottom k.
4. Weights: each long gets +1/k and each short gets -1/k, so gross exposure is
   2 (long 100%, short 100% of NAV). All other futures get 0.
5. Rebalance monthly and replace the whole portfolio with the new target
   weights. There is no stop-loss or volatility scaling.

Implementation notes
* The decision date t is the last row of ``prices``. The close 252 sessions
  before t is row -253 and the close 21 sessions before t is row -22; the signal
  is the product of (1 + daily return) for the returns ending at rows -252 ..
  -22, i.e. the compounded growth from row -253 to row -22.
* "Available" means the future has 253 rows of non-missing prices ending at t
  and a finite signal; futures with any NaN in that window are skipped.
* Ties in the ranking are broken by ticker name so the output is deterministic.
* If k = floor(n/3) is 0 the portfolio is all cash. The extraction notes
  suggested holding cash below 6 available futures; that is not in the rules,
  so it is not applied (with 29 futures it would never bind anyway).
* Each weight is scaled by (1 - 1e-12) so floating-point rounding cannot push
  gross exposure above the engine's 2.0 cap; the difference is negligible.
* The engine's forced first decision is not a month-end; the same rule is
  applied there with the latest close as t.
* lookback = 300 sessions comfortably covers the 253 rows needed.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_LAG = 252      # sessions before t where the momentum window starts
SKIP = 21           # sessions before t where the window ends
MIN_ROWS = LONG_LAG + 1
GROSS_SAFETY = 1.0 - 1e-12


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "RTY=F", "YM=F",
        "ZT=F", "ZF=F", "ZN=F", "ZB=F",
        "CL=F", "NG=F", "HO=F", "RB=F",
        "GC=F", "SI=F", "HG=F", "PL=F",
        "ZC=F", "ZS=F", "ZW=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F",
        "6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < MIN_ROWS:
            return {}
        window = prices.iloc[-MIN_ROWS:]
        rets = window.pct_change().iloc[1:-SKIP]   # returns ending at rows -252 .. -22

        signals: dict[str, float] = {}
        for t in self.universe:
            if t not in window.columns or not bool(window[t].notna().all()):
                continue
            growth = float(np.prod(1.0 + rets[t].to_numpy(dtype=float)))
            if math.isfinite(growth):
                signals[t] = growth - 1.0

        n = len(signals)
        k = n // 3
        if k == 0:
            return {}

        ranked = sorted(signals, key=lambda t: (-signals[t], t))
        w = GROSS_SAFETY / k
        out: dict[str, float] = {t: 0.0 for t in self.universe}
        for t in ranked[:k]:
            out[t] = float(w)
        for t in ranked[-k:]:
            out[t] = float(-w)
        return out
