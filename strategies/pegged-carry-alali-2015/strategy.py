"""Carry trade with a dollar-pegged currency (Qatari riyal).

Paper: AlAli, M. S. and AlKulaib, Y. A. (2015), "Carry Trade Profitability Using
Pegged Currency: A Case of the Qatari Riyal", International Journal of Economics
and Finance 7(10), 215-220. doi:10.5539/ijef.v7n10p215

Rules (meta.json "rules"):
1. Trade four pairs: GBP_USD, USD_JPY, USD_CHF and USD_CAD. The US dollar takes
   the place of the Qatari riyal, which is pegged to it.
2. Decide on the last session of each month and hold the positions for one month,
   until the next month-end decision.
3. For each pair, read the annual interest-rate difference (base currency rate
   minus quote currency rate) on the decision date. If it is positive, go long the
   pair; if it is negative, go short the pair, so that the higher-rate currency is
   always held against the lower-rate one. If it is exactly zero or missing, hold
   nothing in that pair (our choice). No exchange-rate forecast, filter or
   threshold is used.
4. Give each pair a notional weight of 25% of NAV with the sign from the previous
   rule (equal weighting of the pairs is our choice), for a gross exposure of at
   most 100%.

Implementation notes
* ctx.carry[pair] is r(base) - r(quote), so its sign is the sign of the position.
  For USD_JPY, USD_CHF and USD_CAD a positive value means long US dollars.
* A missing or non-finite rate difference gives that pair weight 0. The other
  pairs stay at 25% each (nothing is redistributed).
* Every decision resets the weights to +/-25%. The engine's forced initial
  decision, which need not be a month-end, applies the same rule.
* The signal uses no price history, so lookback is 1.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.25


class Strategy(BaseStrategy):
    universe = ["GBP_USD", "USD_JPY", "USD_CHF", "USD_CAD"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target: dict[str, float] = {}
        for pair in self.universe:
            rate_gap = ctx.carry.get(pair)
            if rate_gap is None or not math.isfinite(rate_gap) or rate_gap == 0.0:
                target[pair] = 0.0
            else:
                target[pair] = SLICE if rate_gap > 0.0 else -SLICE
        return target
