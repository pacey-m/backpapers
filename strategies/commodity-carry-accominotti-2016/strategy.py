"""Commodity futures carry: long backwardation, short contango.

Paper: Accominotti, O. and Chambers, D. (2016), "If You're So Smart: John
Maynard Keynes and Currency Speculation in the Interwar Years", The Journal of
Economic History. doi:10.1017/s0022050716000589
(The paper studies currency carry; meta.json transfers the idea to commodities.)

Rules (meta.json "rules"):
1. The universe is 15 commodity futures: CL=F, NG=F, RB=F, HO=F, GC=F, SI=F,
   HG=F, PL=F, ZC=F, ZS=F, ZW=F, ZM=F, ZL=F, LE=F and HE=F.
2. On the last session of each month, read each future's annualised roll yield
   on that date (front contract against next contract; positive means
   backwardation).
3. Keep only the futures that have a finite roll yield and a price on the
   decision date. Call their number N and set k = floor(N / 3), which is 5 when
   all 15 are available.
4. Rank these futures by roll yield. Go long the k with the highest roll yield
   and short the k with the lowest, whatever the sign of the yields.
5. Each long position has weight +1/k and each short position has weight -1/k,
   so the long leg is 100% of NAV in notional, the short leg is 100%, and gross
   exposure is 2.
6. All other futures have zero weight. If N is below 6, hold no positions.
7. Positions are held until the next month-end rebalance.

Implementation notes
* The roll yield is ctx.carry; a future missing from it is not eligible.
* One ranking, highest roll yield first, gives both legs: the first k are long
  and the last k are short, so the legs never overlap. The sort is stable, so
  tied futures keep the order of the instrument list.
* The engine's forced initial decision (not a month-end) is traded the same way.
* Only the decision date's price is needed, so lookback = 1.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

FRACTION_DIVISOR = 3  # each leg holds floor(N / 3) futures
MIN_ELIGIBLE = 6
LEG_NOTIONAL = 1.0


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F",
        "ZC=F", "ZS=F", "ZW=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F",
    ]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        eligible = [
            t for t in self.universe
            if t in ctx.carry
            and math.isfinite(ctx.carry[t])
            and t in close.index
            and math.isfinite(close[t])
        ]
        target = {t: 0.0 for t in self.universe}
        if len(eligible) < MIN_ELIGIBLE:
            return target

        k = len(eligible) // FRACTION_DIVISOR
        ranked = sorted(eligible, key=lambda t: ctx.carry[t], reverse=True)
        size = LEG_NOTIONAL / k
        for ticker in ranked[:k]:
            target[ticker] = size
        for ticker in ranked[-k:]:
            target[ticker] = -size
        return target
