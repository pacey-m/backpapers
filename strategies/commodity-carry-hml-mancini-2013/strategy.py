"""Two-by-two carry sort on commodity futures.

Paper: Mancini, L., Ranaldo, A. and Wrampelmeyer, J. (2013), "Liquidity in the
Foreign Exchange Market: Measurement, Commonality, and Risk Premiums", The
Journal of Finance. doi:10.1111/jofi.12053
(The paper sorts currencies. Applying the sort to commodity futures is an
extension, see meta.json "replication".)

Rules (meta.json "rules"):
1. Universe: CL=F, NG=F, RB=F, HO=F, GC=F, SI=F, HG=F, PL=F, ZC=F, ZS=F, ZW=F,
   ZM=F, ZL=F, LE=F and HE=F.
2. At the close of the last session of each month, read each future's annualised
   roll yield, front contract against the next (positive = backwardation). Use
   the value on that date, with no smoothing, lag or seasonal adjustment.
3. Rank the markets that have a roll yield by it. Go long the two with the
   highest values, each at +50% of NAV, so the long leg totals +100%.
4. Go short the two with the lowest values, each at -50% of NAV, so the short
   leg totals -100%. All other markets get zero weight.
5. Hold for one month, then re-rank and reset the weights at the next month-end.
   There is no volatility scaling, stop or trend filter.

Implementation notes
* The roll yield is ctx.carry[ticker]. Only markets with a finite value on the
  decision date are ranked.
* With fewer than four ranked markets, all weights are zero, because the two
  legs cannot both be filled with different markets.
* One stable ranking from highest to lowest is used for both legs: the longs are
  its first two markets and the shorts its last two. Tied markets keep the order
  of the universe list, so the legs never overlap.
* The engine's forced initial decision is not a month-end; all weights are zero
  there, so the first positions are formed at a month-end.
* The signal needs no price history, so lookback is kept short.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LEG_SIZE = 2
LONG_WEIGHT = 0.50
SHORT_WEIGHT = -0.50


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F",
        "ZC=F", "ZS=F", "ZW=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F",
    ]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}
        if not ctx.is_month_end:
            return target

        available = [
            t for t in self.universe
            if t in ctx.carry and math.isfinite(ctx.carry[t])
        ]
        if len(available) < 2 * LEG_SIZE:
            return target

        # sorted() is stable, also with reverse=True: ties keep universe order.
        ranked = sorted(available, key=lambda t: ctx.carry[t], reverse=True)
        for ticker in ranked[:LEG_SIZE]:
            target[ticker] = LONG_WEIGHT
        for ticker in ranked[-LEG_SIZE:]:
            target[ticker] = SHORT_WEIGHT
        return target
