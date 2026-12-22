"""Agricultural futures return predictability: 1-month time-series momentum.

Paper: He, L.-Y., Yang, S., Xie, W.-S. and Han, Z.-H. (2014), "Contemporaneous
and Asymmetric Properties in the Price-Volume Relationships in China's
Agricultural Futures Markets", Emerging Markets Finance and Trade 50(sup1).
doi:10.2753/ree1540-496x5001s110

Rules (meta.json "rules"):
1. Universe: ZS=F, ZM=F, ZC=F, KE=F, YO=F, front contracts with back-adjusted
   prices.
2. Decision on the last session of each week. For each market, compute the
   20-session return as close(t)/close(t-20)-1 from the adjusted series.
3. If the return is greater than 0, the target weight is +0.20. If it is less
   than 0, the target weight is -0.20. If it equals 0 or data is missing, the
   weight is 0.
4. Gross exposure is therefore at most 1.0. The rest of the capital is held in
   cash, which earns nothing.
5. Positions are held until the next weekly decision. The rule is long and
   short, so it is expected to be net long in only about half of the market
   states.

Implementation notes
* rebalance = "W": the engine calls weights on the last NYSE session of each
  week (plus one forced initial decision, which is usually not a week-end; the
  same rule is applied there).
* close(t-20) is the row 20 sessions before the last row, so at least 21
  observations are needed; a market with fewer, or with a NaN or non-positive
  price at either end (back-adjusted levels can in principle fall to zero or
  below, which makes the ratio meaningless), is treated as missing data and
  gets weight 0.
* Weights are notional exposure; futures need no cash and pay no borrow rate.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LOOKBACK_SESSIONS = 20
WEIGHT = 0.20


class Strategy(BaseStrategy):
    universe = ["ZS=F", "ZM=F", "ZC=F", "KE=F", "YO=F"]
    rebalance = "W"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            w = 0.0
            if t in prices.columns and len(prices) >= LOOKBACK_SESSIONS + 1:
                now = float(prices[t].iloc[-1])
                past = float(prices[t].iloc[-1 - LOOKBACK_SESSIONS])
                if (math.isfinite(now) and math.isfinite(past)
                        and now > 0.0 and past > 0.0):
                    ret = now / past - 1.0
                    if ret > 0.0:
                        w = WEIGHT
                    elif ret < 0.0:
                        w = -WEIGHT
            out[t] = w
        return out
