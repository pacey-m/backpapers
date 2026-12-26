"""Commodity futures term structure (long backwardation, short contango).

Paper: Erb, C. B. and Harvey, C. R. (2006), "The Strategic and Tactical Value of
Commodity Futures", Financial Analysts Journal 62(2), 69-97.
doi:10.2469/faj.v62.n2.4084

Rules (meta.json "rules"):
1. The universe is the 23 commodity futures listed in the instruments, each held
   through its front contract.
2. Rebalance on the last session of each month.
3. For each market, read its annualised roll yield (front contract against the
   next contract; positive means backwardation) on the decision date.
4. A market is eligible if its roll yield on the decision date is available and
   finite and it has a valid price on that date. If fewer than 6 markets are
   eligible, hold no positions.
5. Rank the eligible markets by roll yield from highest to lowest. Let k be the
   number of eligible markets divided by 3, rounded down.
6. Go long the k markets with the highest roll yield, each with weight +0.5/k of
   NAV.
7. Go short the k markets with the lowest roll yield, each with weight -0.5/k of
   NAV.
8. All other markets get weight 0. Gross exposure is 100% of NAV (50% long, 50%
   short), and positions are held until the next month-end.

Implementation notes
* The roll yield is the engine's ctx.carry. It is never computed from the
  back-adjusted prices.
* A "valid price" is a finite last row of ``prices``.
* Equal roll yields are ranked by ticker name (A to Z, highest rank first), so
  the result is deterministic.
* Only the decision date's price is needed, so lookback = 1.
* The engine's forced initial decision, which is not a month-end, applies the
  same rules.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_ELIGIBLE = 6
GROUPS = 3
LEG_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        last = prices.iloc[-1]
        eligible: list[tuple[float, str]] = []
        for ticker in self.universe:
            roll_yield = ctx.carry.get(ticker)
            if roll_yield is None or not math.isfinite(roll_yield):
                continue
            if ticker not in last.index or not math.isfinite(last[ticker]):
                continue
            eligible.append((float(roll_yield), ticker))

        target = {ticker: 0.0 for ticker in self.universe}
        if len(eligible) < MIN_ELIGIBLE:
            return target

        ranked = sorted(eligible, key=lambda item: (-item[0], item[1]))
        k = len(ranked) // GROUPS
        for _, ticker in ranked[:k]:
            target[ticker] = LEG_WEIGHT / k
        for _, ticker in ranked[-k:]:
            target[ticker] = -LEG_WEIGHT / k
        return target
