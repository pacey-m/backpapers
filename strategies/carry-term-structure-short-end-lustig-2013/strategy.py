"""G10 carry, currency by currency against the US dollar.

Paper: Lustig, H. N., Stathopoulos, A. and Verdelhan, A. (2019), "The Term
Structure of Currency Carry Trade Risk Premia", American Economic Review
109(12), 4142-4177. doi:10.1257/aer.20180098 (first public 2013-11).

Rules (meta.json "rules"):
1. Universe: the nine non-US G10 currencies of Australia, Canada, Germany
   (traded as the euro), Japan, New Zealand, Norway, Sweden, Switzerland and
   the United Kingdom, each against the US dollar. Decide on the last session of
   each month and hold for one month.
2. For each currency, compare its current short-term interest rate with the US
   short-term rate. If the foreign rate is higher, go long the foreign currency
   against the dollar.
3. If the US rate is higher than the foreign rate, go short the foreign currency
   against the dollar (long the dollar). If the two rates are exactly equal,
   hold no position in that currency (our choice).
4. Each currency's position has an absolute weight of 1/9 of NAV, so the
   portfolio is the equal-weighted average of the nine single-currency
   strategies, with gross exposure of at most 1. There is no volatility scaling,
   filter or stop.

Implementation notes
* ctx.carry[pair] is r(base) - r(quote), and a positive weight is long the base
  currency. The weight is therefore sign(carry) / 9 for every pair. For X_USD
  pairs a positive difference means the foreign rate is higher (long X). For
  USD_X pairs it means the US rate is higher (long USD, short X).
* A pair whose rate or latest price is missing on the decision date gets weight
  0. The other pairs stay at 1/9 (no renormalising).
* The signal needs no price history, so lookback = 1.
* The engine's forced initial decision, which need not be a month-end, applies
  the same rule to the rates known on that date.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = [
    "AUD_USD",
    "USD_CAD",
    "EUR_USD",
    "USD_JPY",
    "NZD_USD",
    "USD_NOK",
    "USD_SEK",
    "USD_CHF",
    "GBP_USD",
]
SLICE = 1.0 / 9.0


class Strategy(BaseStrategy):
    universe = list(PAIRS)
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        latest = prices.iloc[-1]
        target: dict[str, float] = {}
        for pair in self.universe:
            rate_diff = ctx.carry.get(pair)
            if (
                rate_diff is None
                or not math.isfinite(rate_diff)
                or not math.isfinite(latest[pair])
                or rate_diff == 0.0
            ):
                target[pair] = 0.0
            else:
                target[pair] = SLICE if rate_diff > 0.0 else -SLICE
        return target
