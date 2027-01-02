"""Dollar-peg (UAE dirham) monthly carry trade.

Paper: AlAli, M. S. (2016), "The Use of Gulf Cooperation Council Currencies in
Carry Trade: A Case Study of United Arab Emirates Dirham", International Journal
of Financial Research 7(4), 117-126. doi:10.5430/ijfr.v7n4p117

Rules (meta.json "rules"):
1. Trade four currency pairs: USD_JPY, GBP_USD, USD_CAD and USD_CHF. The US
   dollar takes the place of the UAE dirham, which is pegged to it.
2. On the last session of each month, read each pair's annual interest rate
   difference (base currency rate minus quote currency rate) as of that date.
   If it is positive, go long the pair (long the base, short the quote). If it is
   negative, short the pair. This always holds the higher-rate currency and
   shorts the lower-rate one. No exchange rate forecast is used. If the
   difference is exactly zero or missing, hold nothing in that pair (our choice).
3. Give each pair an absolute weight of 25% of NAV, so gross exposure is at most
   100% with no added leverage. The equal weighting follows the paper's averaging
   of results across pairs; the paper does not define a combined portfolio more
   precisely.
4. Hold the positions until the next month-end, then repeat: a pair's side flips
   when the sign of its interest rate difference changes, and weights are reset
   to 25%.

Implementation notes
* ctx.carry[pair] is r(base) - r(quote), so a positive weight on the pair is long
  the higher-rate currency when the difference is positive.
* The weight of a pair with no position is not redistributed to the others.
* Every decision returns all four weights, which resets them to 25%.
* The signal needs no price history, so lookback is 1.
* The engine's one forced initial decision is not necessarily a month-end; the
  same rule is applied to the rate differences known on that date.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

PAIR_WEIGHT = 0.25


class Strategy(BaseStrategy):
    universe = ["USD_JPY", "GBP_USD", "USD_CAD", "USD_CHF"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target: dict[str, float] = {}
        for pair in self.universe:
            difference = ctx.carry.get(pair)
            # A missing (None or NaN) or zero difference means no position.
            if difference is None or pd.isna(difference) or difference == 0:
                target[pair] = 0.0
            else:
                target[pair] = PAIR_WEIGHT if difference > 0 else -PAIR_WEIGHT
        return target
