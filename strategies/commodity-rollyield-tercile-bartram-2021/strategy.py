"""Commodity carry terciles from futures roll yield.

Paper: Bartram, S. M., Lohre, H., Pope, P. F. and Ranganathan, A. (2021),
"Navigating the Factor Zoo Around the World: An Institutional Investor
Perspective", Journal of Business Economics 91, 655-703.
doi:10.1007/s11573-021-01035-y

Rules (meta.json "rules"):
1. Universe: the 23 commodity futures listed in instruments. On each month-end
   decision date, use only contracts with a valid roll yield and enough price
   history.
2. Signal: each future's annualised roll yield (front versus next contract,
   positive = backwardation) on the decision date, as supplied by the engine.
3. Rank the available commodities by roll yield, from highest to lowest. With N
   available, let k = round(N/3), at least 2.
4. Long the top k commodities, each at weight +0.5/k. Short the bottom k
   commodities, each at weight -0.5/k. The middle group gets weight 0. Gross
   exposure is 1.0 and net exposure is about 0.
5. Rebalance on the last NYSE session of each month. Trades execute at the next
   session's close. Hold the weights unchanged between rebalances.
6. If fewer than 6 commodities have a valid signal, hold no positions (all
   weights 0).

Implementation notes
* The roll yield is ctx.carry[ticker]. A market is "available" when it has a
  finite roll yield in ctx.carry and a finite, positive close on the decision
  date. The signal does not use past prices, so "enough price history" is read
  in its simplest form: a valid price on the decision date.
* k = Python round(N/3) with a minimum of 2. N/3 never ends in .5, so rounding
  is unambiguous. With N >= 6 the long and short groups never overlap.
* Ties in roll yield are broken deterministically by ticker name.
* The engine's forced first decision (not a month-end) applies the same rule.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LEG_GROSS = 0.5
MIN_K = 2
MIN_AVAILABLE = 6


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        last = prices.iloc[-1]

        signals: list[tuple[float, str]] = []
        for t in self.universe:
            if t not in ctx.carry or t not in last.index:
                continue
            ry = ctx.carry[t]
            px = last[t]
            if ry is None or px is None:
                continue
            ry, px = float(ry), float(px)
            if not (math.isfinite(ry) and math.isfinite(px)) or px <= 0.0:
                continue
            signals.append((ry, t))

        n = len(signals)
        if n < MIN_AVAILABLE:
            return out

        k = max(round(n / 3), MIN_K)
        ranked = sorted(signals, key=lambda s: (-s[0], s[1]))
        for _, t in ranked[:k]:
            out[t] = LEG_GROSS / k
        for _, t in ranked[-k:]:
            out[t] = -LEG_GROSS / k
        return out
