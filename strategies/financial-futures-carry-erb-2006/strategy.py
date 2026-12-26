"""Term-structure carry in bond, equity-index and currency futures.

Paper: Erb, C. B. and Harvey, C. R. (2006), "The Strategic and Tactical Value of
Commodity Futures", Financial Analysts Journal 62(2), 69-97.
doi:10.2469/faj.v62.n2.4084
(The paper studies commodities. Applying its term-structure signal to financial
futures is an extension of it; see meta.json "replication".)

Rules (meta.json "rules"):
1. On the last session of each month, read the annualised roll yield (front
   contract against next contract; positive means backwardation) of each of the
   16 futures on that date.
2. There are three groups: bonds (ZT=F, ZF=F, ZN=F, ZB=F), equity indices
   (ES=F, NQ=F, RTY=F, YM=F) and currencies (6E=F, 6J=F, 6B=F, 6A=F, 6C=F, 6S=F,
   6M=F, 6N=F). Each group is ranked and traded on its own.
3. In each group, keep only the markets that have a finite roll yield and a price
   on the decision date; call their number n and let k be n divided by 2,
   rounded down.
4. Rank the group's available markets from highest to lowest roll yield. Go long
   the top k and short the bottom k. With an odd n, the middle market gets zero
   weight. Ties are broken by the order in which the tickers are listed above.
5. Each group has a long side of +1/3 of NAV and a short side of -1/3 of NAV in
   notional, split equally among the k markets on that side. With all markets
   available, each bond and equity-index position is 1/6 in absolute value and
   each currency position is 1/12.
6. A group with fewer than 2 available markets has zero weight. Its share is not
   moved to the other groups.
7. Gross exposure is at most 2 and net exposure is zero. There is no volatility
   or duration scaling. Positions are held until the next month-end rebalance.

Implementation notes
* The roll yield is ctx.carry; nothing is derived from the back-adjusted prices.
* Only the decision date's prices are needed, so lookback = 1.
* Ties: Python's sort is stable, so among equal roll yields the market listed
  first ranks higher.
* The engine's one forced initial decision, two sessions before OOS_START, is not
  a month-end; the same ranking is applied to that date's roll yields.
* If floating-point rounding lifts gross exposure above 2, all weights are scaled
  down by a negligible amount to stay within the limit.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

BONDS = ["ZT=F", "ZF=F", "ZN=F", "ZB=F"]
EQUITIES = ["ES=F", "NQ=F", "RTY=F", "YM=F"]
CURRENCIES = ["6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F", "6M=F", "6N=F"]
GROUPS = [BONDS, EQUITIES, CURRENCIES]
SIDE_NOTIONAL = 1.0 / 3.0
MAX_GROSS = 2.0
ROUNDING_MARGIN = 1e-12


class Strategy(BaseStrategy):
    universe = BONDS + EQUITIES + CURRENCIES
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        last = prices.iloc[-1]
        target = {t: 0.0 for t in self.universe}

        for group in GROUPS:
            available = [
                t for t in group
                if math.isfinite(ctx.carry.get(t, math.nan))
                and math.isfinite(last.get(t, math.nan))
            ]
            k = len(available) // 2
            if k == 0:
                continue
            ranked = sorted(available, key=lambda t: -ctx.carry[t])
            size = SIDE_NOTIONAL / k
            for t in ranked[:k]:
                target[t] = size
            for t in ranked[-k:]:
                target[t] = -size

        gross = sum(abs(w) for w in target.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross * (1.0 - ROUNDING_MARGIN)
            target = {t: w * scale for t, w in target.items()}
        return target
