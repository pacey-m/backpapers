"""Equity index futures discount carry (cross-sectional long-short).

Paper: Peng, W. (2026), "Structural Alpha: A Missing Category in China's Index
Enhancement Market - A Three-Layer Attribution Framework for Futures-Based
Index Enhancement Products", Zenodo. doi:10.5281/zenodo.24241639

Rules (meta.json "rules"):
1. Universe: ES=F, NQ=F, RTY=F, YM=F (front contracts, back-adjusted).
2. At the last session of each month, read each future's annualised roll yield
   (front against next contract; positive = backwardation/discount).
3. Rank the four futures by roll yield. Go long the two with the highest roll
   yield at +0.40 NAV notional each. Go short the two with the lowest roll
   yield at -0.40 NAV notional each. Gross exposure is 1.6.
4. Hold until the next month-end rebalance, then recompute. If any roll yield
   is missing on a date, hold the previous weights.

Implementation notes
* Roll yield is the engine's ``ctx.carry[ticker]`` on the decision date.
* If any of the four roll yields is missing (or not finite), return ``None``
  so the previous weights are kept untouched (no trade). Before the first
  complete set of roll yields, this means the portfolio stays flat.
* Ties are broken by the universe order ES, NQ, RTY, YM (earlier ranks higher).
* Net exposure is zero (two longs, two shorts of equal size).
* The engine's forced first decision is not a month-end; it trades like any
  other decision if all four roll yields are available.
* Prices are not used by the signal; lookback is kept small.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LEG_WEIGHT = 0.40
N_LONG = 2


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "RTY=F", "YM=F"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        carry: dict[str, float] = {}
        for t in self.universe:
            value = ctx.carry.get(t)
            if value is None or not math.isfinite(float(value)):
                return None  # missing roll yield: hold previous weights
            carry[t] = float(value)

        order = sorted(
            range(len(self.universe)),
            key=lambda i: (-carry[self.universe[i]], i),
        )
        ranked = [self.universe[i] for i in order]
        longs = set(ranked[:N_LONG])
        return {t: (LEG_WEIGHT if t in longs else -LEG_WEIGHT) for t in self.universe}
