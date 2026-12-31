"""Commodity futures carry: two most backwardated minus two least backwardated.

Paper: Accominotti, O. and Chambers, D. (2016), "If You're So Smart: John Maynard
Keynes and Currency Speculation in the Interwar Years", The Journal of Economic
History 76(2), 342-386. doi:10.1017/s0022050716000589
(The paper applies the carry rule to interwar currencies; applying it to
commodity futures is our test, not the authors'.)

Rules (meta.json "rules"):
1. Universe: the commodity futures CL=F, BZ=F, NG=F, RB=F, HO=F, GC=F, SI=F,
   HG=F, PL=F, PA=F, ZC=F, ZS=F, ZW=F, KE=F, ZM=F, ZL=F, LE=F, HE=F and GF=F
   (our choice of market: the authors rank currencies with active forward
   markets).
2. At the last session of each month, measure each market's carry as its
   annualised roll yield (front contract against next contract, positive =
   backwardation) on that date. This is the futures counterpart of the authors'
   forward discount (our choice of measure). Markets with no roll yield or price
   on that date are left out of the ranking.
3. Rank the markets by carry. The High portfolio is the two with the highest roll
   yield and the Low portfolio is the two with the lowest.
4. Weight each High market at +50% of NAV and each Low market at -50% of NAV,
   giving +100% long and -100% short (gross exposure 2). All other markets get
   zero weight. There is no volatility scaling, filter or stop.
5. Rebalance every month-end back to these weights and hold them until the next
   month-end.

Implementation notes
* The roll yield is ctx.carry. The two highest are bought even if negative and
  the two lowest are shorted even if positive.
* There is a single ranking, by roll yield from high to low, with ties kept in
  the order of the instruments list. High is its first two markets and Low its
  last two, so the two portfolios never overlap.
* If fewer than four markets have both a roll yield and a price on the decision
  date, all weights are zero.
* The engine's one forced initial decision, before OOS_START, is not a
  month-end; the same ranking is applied to that date's roll yields.
* Only the decision date's price is used (to check the market is priced), so a
  short lookback is enough.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LEG_SIZE = 2
LEG_WEIGHT = 0.50


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
    ]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        valid = [
            t for t in self.universe
            if t in ctx.carry
            and math.isfinite(ctx.carry[t])
            and t in close.index
            and pd.notna(close[t])
        ]
        target = {t: 0.0 for t in self.universe}
        if len(valid) < 2 * LEG_SIZE:
            return target

        # sorted() is stable, so ties stay in instruments-list order.
        ranked = sorted(valid, key=lambda t: -ctx.carry[t])
        for t in ranked[:LEG_SIZE]:
            target[t] = LEG_WEIGHT
        for t in ranked[-LEG_SIZE:]:
            target[t] = -LEG_WEIGHT
        return target
