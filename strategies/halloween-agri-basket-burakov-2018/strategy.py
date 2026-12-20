"""Halloween effect in an agricultural commodity futures basket.

Paper: Burakov, D. V. and Freidin, M. (2018), "Is the Halloween Effect Present
on the Markets for Agricultural Commodities?", Agris on-line Papers in Economics
and Informatics 10(2), 23-32. doi:10.7160/aol.2018.100203

Rules (meta.json "rules"):
1. Universe: ZC=F, ZS=F, ZL=F, TT=F, KT=F, equal weight, with each position at
   20% of NAV in absolute value.
2. Decision on the last session of each month (rebalance M). Orders fill at the
   next session's close, as the engine does.
3. Winter regime: months November to April. In this regime every future has
   weight +0.20. It starts at the October month-end decision and holds through
   the March month-end decision.
4. Summer regime: months May to October. In this regime every future has weight
   -0.20. It starts at the April month-end decision and holds through the
   September month-end decision.
5. So at the April month-end decision, set weights to -0.20. At the October
   month-end decision, set weights to +0.20. At other month-ends keep the
   regime's weights.
6. Gross exposure is 1.0 and the strategy is always invested, with no cash
   filter. Net exposure alternates between +1.0 and -1.0.

Implementation notes
* The regime depends only on the calendar month of the decision date:
  October to March -> +0.20 per future; April to September -> -0.20.
* "Keep the regime's weights" is read as: return the regime's target weights
  (+/-0.20 each) at every month-end, so positions are reset to exactly 20% of
  NAV each month (drift between month-ends is undone). Mid-regime this trades
  only the small drift.
* The engine's forced first decision (two sessions before 2018-01-01) falls in
  December, so it uses the calendar month the same way (long).
* A future whose latest price is missing gets weight 0; the others stay at
  their 20% weight (the engine should never pass a missing price).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

POSITION = 0.20
LONG_MONTHS = {10, 11, 12, 1, 2, 3}  # decisions that set/hold the winter (long) regime


class Strategy(BaseStrategy):
    universe = ["ZC=F", "ZS=F", "ZL=F", "TT=F", "KT=F"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        sign = 1.0 if ctx.date.month in LONG_MONTHS else -1.0
        last = prices.iloc[-1]
        out: dict[str, float] = {}
        for t in self.universe:
            px = last.get(t) if t in prices.columns else None
            if px is None or not math.isfinite(float(px)):
                out[t] = 0.0
            else:
                out[t] = float(sign * POSITION)
        return out
