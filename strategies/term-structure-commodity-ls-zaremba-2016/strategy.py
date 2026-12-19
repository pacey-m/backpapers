"""Commodity term-structure (roll yield) long-short.

Paper: Zaremba, A. (2016), "Strategies Based on Momentum and Term Structure in
Financialized Commodity Markets", Business and Economics Research Journal 7(1),
31-46. doi:10.20409/berj.2016116803

Rules (meta.json "rules"):
1. Universe: the 22 listed commodity futures (front contract each).
2. At each month-end session, read each future's annualised roll yield (front
   vs next contract; positive = backwardation) on that date.
3. Rank the futures with a valid roll yield by that value. Split at the median:
   the top half is the long group and the bottom half is the short group. If
   the count is odd, leave the median one out.
4. Weights: each long gets +0.5/N_long and each short gets -0.5/N_short, so
   gross exposure is 1.0 and net exposure is 0. Rebalance fully each month-end.
5. No leverage beyond this. Idle capital earns nothing.

Implementation notes
* The roll yield is ``ctx.carry[ticker]`` on the decision date. A future that is
  missing from ``ctx.carry`` or has a NaN/inf value is not ranked and gets
  weight 0.
* Ties are broken deterministically by ticker name: futures are sorted by
  (roll yield, ticker), the lower half is short and the upper half is long.
* The rules set no minimum number of valid futures. The extraction notes
  mention "fewer than 6 valid, hold nothing", but that filter is not in the
  rules, so it is not applied. The only guard is the one the rules imply: with
  fewer than 2 valid futures no long and short group can be formed, so the
  portfolio is flat.
* Every universe ticker gets an explicit weight (0 when not selected), so the
  book is fully rebalanced at each month-end.
* The engine's forced first decision (two sessions before OOS_START) is not a
  month-end; there the carry on that date is used in the same way.
* Prices are not needed for the signal; lookback is kept small.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SIDE_GROSS = 0.5

UNIVERSE = [
    "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
    "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
    "ZC=F", "ZS=F", "ZW=F", "ZM=F", "ZL=F",
    "LE=F", "HE=F", "GF=F",
    "KT=F", "YO=F", "CJ=F", "TT=F",
]


class Strategy(BaseStrategy):
    universe = UNIVERSE
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}

        valid: list[tuple[float, str]] = []
        for t in self.universe:
            value = ctx.carry.get(t)
            if value is None:
                continue
            value = float(value)
            if math.isfinite(value):
                valid.append((value, t))

        half = len(valid) // 2
        if half < 1:
            return out

        ranked = sorted(valid)  # ascending by roll yield, ties by ticker
        shorts = [t for _, t in ranked[:half]]
        longs = [t for _, t in ranked[-half:]]

        for t in longs:
            out[t] = SIDE_GROSS / len(longs)
        for t in shorts:
            out[t] = -SIDE_GROSS / len(shorts)
        return out
