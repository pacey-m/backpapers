"""G10 carry by the sign of the interest differential.

Paper: Berge, T. J., Jordà, Ò. and Taylor, A. M. (2011), "Currency Carry
Trades", NBER International Seminar on Macroeconomics.
doi:10.1086/658309

Rules (meta.json "rules"):
1. Trade nine currencies against the US dollar: the euro (standing for Germany),
   pound, Australian dollar, New Zealand dollar, yen, Swiss franc, Canadian
   dollar, Norwegian krone and Swedish krona, using the pairs EUR_USD, GBP_USD,
   AUD_USD, NZD_USD, USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK.
2. Decide on the last session of each month, using the interest rates known on
   that date, and hold the positions for one month.
3. For each currency, compare its interest rate with the US rate: go long the
   foreign currency against the dollar if its rate is higher, and short it if its
   rate is lower, with no position if the two are equal or the rate is
   unavailable (our choice for these two cases). In pair terms, the sign of each
   weight equals the sign of the pair's interest-rate difference (base minus
   quote), so for USD_XXX pairs a higher foreign rate means a short position in
   the pair. Use no exchange-rate forecast, ranking or filter.
4. Weight the currencies equally: each has a weight of +1/9 or -1/9 of NAV (0 if
   it has no position), so gross exposure is at most 100% (our choice of gross
   exposure).

Implementation notes
* ctx.carry[pair] is r(base) - r(quote) on the decision date, which is the
  difference rule 3 refers to. Its sign is the sign of the weight for every pair,
  with no further flip for USD_XXX pairs.
* A pair that is missing from ctx.carry, or has a non-finite or exactly zero
  difference, gets weight 0. The other pairs stay at 1/9.
* No price history is used, so lookback is kept minimal.
* The engine's one forced initial decision, before reporting starts, is not a
  month-end. The same rule is applied to the rates known on that date.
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
            else:
                target[pair] = SLICE if diff > 0.0 else -SLICE
        return target
