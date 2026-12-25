"""Forward premium carry trade against the US dollar.

Paper: Fama, E. F. (1984), "Forward and spot exchange rates", Journal of
Monetary Economics 14(3), 319-338. doi:10.1016/0304-3932(84)90046-1

Rules (meta.json "rules"):
1. The universe is nine currency pairs against the US dollar: EUR_USD, GBP_USD,
   AUD_USD, NZD_USD, USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK.
2. On the last session of each month, read each pair's annual interest-rate
   difference (the rate of the base currency minus the rate of the quote
   currency), as known on that date. This stands in for the one-month forward
   premium through covered interest parity.
3. If the difference is positive (the base currency yields more), set the pair's
   weight to +1/9 (long the base currency, short the quote currency).
4. If the difference is negative, set the pair's weight to -1/9 (short the base
   currency, long the quote currency).
5. If the difference is exactly zero or not available, set the pair's weight to
   0. The other weights stay at 1/9 in size and are not rescaled.
6. Gross exposure is therefore at most 100% of NAV. Positions are held until the
   next month-end, when all weights are set again.

Implementation notes
* The interest-rate difference is ctx.carry[pair] = r(base) - r(quote). Its sign
  is the sign of the weight for both X_USD and USD_X pairs, so nothing is
  inverted.
* A missing or non-finite value counts as "not available".
* The engine's one forced initial decision, two sessions before OOS_START, is not
  a month-end; the same rule is applied to the differences known on that date.
* The signal does not use prices, so lookback is only a few sessions.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 1.0 / 9.0


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD",
        "GBP_USD",
        "AUD_USD",
        "NZD_USD",
        "USD_JPY",
        "USD_CHF",
        "USD_CAD",
        "USD_NOK",
        "USD_SEK",
    ]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target: dict[str, float] = {}
        for pair in self.universe:
            diff = ctx.carry.get(pair)
            if diff is None or not math.isfinite(diff) or diff == 0.0:
                target[pair] = 0.0
            elif diff > 0.0:
                target[pair] = SLICE
            else:
                target[pair] = -SLICE
        return target
