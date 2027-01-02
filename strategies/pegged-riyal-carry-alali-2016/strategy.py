"""Carry trade with a dollar-pegged currency (Saudi riyal, via USD).

Paper: AlAli, M. S., AlAli, L. S. and AlKhalifa, F. K. (2016), "The
Profitability of Using Pegged Currencies in Carry Trade: A Case of Saudi
Riyal", Applied Economics and Finance 3(1), 102-107. doi:10.11114/aef.v3i1.1306

Rules (meta.json "rules"):
1. Trade four currency pairs: USD_JPY, GBP_USD, USD_CAD and USD_CHF. The US
   dollar takes the place of the Saudi riyal, which is pegged to it.
2. Decide on the last session of each month and hold the positions for one
   month, until the next month-end decision (using month-end is our choice).
3. For each pair, read the annual interest-rate difference (base currency minus
   quote currency) on the decision date. If it is positive, go long the pair; if
   negative, short it; if zero or unavailable, hold nothing in that pair (the
   zero and missing cases are our choice). No exchange-rate forecast, filter or
   stop is used.
4. Give each pair an absolute weight of 25% of NAV, signed as above, so gross
   exposure is at most 100%. A pair with no position leaves its share unused.
   There is no volatility scaling. The paper reports the pairs one by one and as
   a cross-pair average; holding them together in equal weights is our choice.

Implementation notes
* ctx.carry[pair] is r(base) - r(quote), so its sign is the sign of the position
  in the pair, whichever side the dollar is on.
* The signal uses no price history, so lookback is a single session.
* All four weights are set at every decision, including the engine's forced
  initial one (which is not a month-end). The weights are reset to 25% each
  month.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.25


class Strategy(BaseStrategy):
    universe = ["USD_JPY", "GBP_USD", "USD_CAD", "USD_CHF"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target: dict[str, float] = {}
        for pair in self.universe:
            carry = float(ctx.carry.get(pair, math.nan))
            if carry > 0.0:
                target[pair] = SLICE
            elif carry < 0.0:
                target[pair] = -SLICE
            else:  # zero or unavailable (NaN)
                target[pair] = 0.0
        return target
