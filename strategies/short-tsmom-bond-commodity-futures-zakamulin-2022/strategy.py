"""Short-term 3-month time-series momentum on Treasury and commodity futures.

Paper: Zakamulin, V. and Giner, J. (2022), "Time series momentum in the US
stock market: Empirical evidence and theoretical analysis", International
Review of Financial Analysis. doi:10.1016/j.irfa.2022.102173
(The paper studies the S&P Composite; this applies its sign-of-past-return
rule to bond and commodity futures as an out-of-paper extension.)

Rules (meta.json "rules"):
1. Universe: ZN=F, ZB=F, GC=F, CL=F, HG=F. Each gets a fixed slot of 20% of NAV.
2. At each month-end session, compute each future's trailing 3-month return as
   the product of the daily back-adjusted returns over the last 63 sessions,
   ending on the decision date.
3. If the return is greater than 0, target weight is +0.20. If it is less than
   or equal to 0, target weight is -0.20.
4. Gross exposure is therefore always 1.0 and there is no cash buffer.
   Rebalance monthly, and hold the target weights until the next month-end.

Implementation notes
* "Product of the daily returns" is read as the compounded return:
  prod(1 + r_d) - 1 over the last 63 daily returns, which needs 64 closes.
  Only the sign matters, and it is computed from returns of the back-adjusted
  series, never from price levels.
* A market without 63 valid daily returns in the window (insufficient history)
  is skipped (weight 0), as the extraction notes ask.
* The engine's forced first decision is not a month-end; the rule is applied
  there to the latest 63 sessions all the same.
* lookback = 80 sessions comfortably holds the 64 closes needed.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 63
SLOT = 0.20


class Strategy(BaseStrategy):
    universe = ["ZN=F", "ZB=F", "GC=F", "CL=F", "HG=F"]
    rebalance = "M"
    lookback = 80

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        daily = prices.pct_change().iloc[-WINDOW:]
        out: dict[str, float] = {}
        for t in self.universe:
            if t not in daily.columns or len(daily) < WINDOW:
                out[t] = 0.0
                continue
            r = daily[t]
            if r.isna().any():
                out[t] = 0.0
                continue
            total = float(np.prod(1.0 + r.to_numpy())) - 1.0
            if not np.isfinite(total):
                out[t] = 0.0
                continue
            out[t] = SLOT if total > 0.0 else -SLOT
        return out
