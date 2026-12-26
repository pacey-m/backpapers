"""G10 currency carry trade against the US dollar.

Paper: Berge, T. J., Jordà, Ò. and Taylor, A. M. (2011), "Currency Carry Trades",
NBER International Seminar on Macroeconomics. doi:10.1086/658309

Rules (meta.json "rules"):
1. The universe is nine currency pairs: EUR_USD, GBP_USD, AUD_USD, NZD_USD,
   USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK.
2. Decide on the last session of each month.
3. For each pair, read its annual interest-rate difference on the decision date
   (rate of the base currency minus rate of the quote currency, which is what a
   long position in the pair earns).
4. If the difference is positive, give the pair a weight of +1/9 of NAV. If it is
   negative, give it a weight of -1/9. If it is exactly zero or unavailable,
   give it a weight of 0.
5. Do not redistribute the weight of a pair with zero weight, so gross exposure
   is at most 1. No volatility scaling, stop-loss or other filter is applied.
6. Hold the positions until the next month-end decision.

Implementation notes
* The difference is ctx.carry[pair] = r(base) - r(quote). The weight is its sign
  times 1/9 for every pair, with no inversion for the USD_XXX pairs.
* A pair missing from ctx.carry, or with a non-finite value, is unavailable and
  gets weight 0.
* The signal does not use prices, so lookback is minimal.
* The engine's one forced initial decision, before reporting starts, is not a
  month-end; the same rule is applied there with the rates known on that date.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = [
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
SLICE = 1.0 / 9.0


class Strategy(BaseStrategy):
    universe = list(PAIRS)
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target: dict[str, float] = {}
        for pair in self.universe:
            diff = ctx.carry.get(pair)
            if diff is None or not math.isfinite(diff) or diff == 0.0:
                target[pair] = 0.0
            else:
                target[pair] = SLICE if diff > 0.0 else -SLICE
        return target
