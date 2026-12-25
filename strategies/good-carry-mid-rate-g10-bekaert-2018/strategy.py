"""Good carry: mid-rate G10 currency carry excluding the extreme currencies.

Paper: Bekaert, G. and Panayotov, G. (2018), "Good Carry, Bad Carry",
Journal of Financial and Quantitative Analysis. doi:10.1017/s0022109019000887

Rules (meta.json "rules"):
1. Universe: ten G10 currencies (USD, EUR, JPY, GBP, CHF, CAD, AUD, NZD, NOK,
   SEK). Each non-USD currency is traded through its pair against USD.
2. At each month-end, read each pair's annual interest-rate difference and
   convert it to each currency's interest rate relative to USD (USD = 0; for
   USD_xxx pairs the currency's relative rate is the negative of the pair's
   base-minus-quote difference).
3. Rank the ten currencies, USD included, from highest to lowest relative rate.
   Exclude rank 1 (highest) and rank 10 (lowest) as the extreme carry currencies.
4. Long currencies: ranks 2 and 3. Short currencies: ranks 8 and 9. Each
   selected currency gets weight 0.5 in absolute terms, expressed against USD
   (long currency = long XXX_USD or short USD_XXX, and the reverse for a short).
5. If USD itself is selected, it takes no position (it is the implicit
   counterpart), so that slot is simply left unfunded.
6. Hold until the next month-end rebalance. Gross exposure is at most 2.

Implementation notes
* ctx.carry[pair] = r(base) - r(quote), so a currency X's rate relative to USD
  is ctx.carry["X_USD"] or -ctx.carry["USD_X"].
* Ties in the ranking are broken alphabetically by currency code.
* If ctx.carry lacks any of the nine pairs (or a value is not finite), the
  ranking cannot be formed and the strategy holds nothing.
* Prices are not used; lookback is kept small. The engine's forced initial
  decision (not a month-end) applies the same rule with that day's carry.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

# currency -> (pair, sign of the pair weight for a LONG position in the currency)
PAIRS = {
    "EUR": ("EUR_USD", 1.0),
    "GBP": ("GBP_USD", 1.0),
    "AUD": ("AUD_USD", 1.0),
    "NZD": ("NZD_USD", 1.0),
    "JPY": ("USD_JPY", -1.0),
    "CHF": ("USD_CHF", -1.0),
    "CAD": ("USD_CAD", -1.0),
    "NOK": ("USD_NOK", -1.0),
    "SEK": ("USD_SEK", -1.0),
}
LONG_RANKS = (2, 3)
SHORT_RANKS = (8, 9)
LEG_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
        "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
    ]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        rates: dict[str, float] = {"USD": 0.0}
        for ccy, (pair, sign) in PAIRS.items():
            diff = ctx.carry.get(pair)
            if diff is None or not math.isfinite(float(diff)):
                return {}
            rates[ccy] = sign * float(diff)

        ranked = sorted(rates, key=lambda c: (-rates[c], c))  # rank 1 = ranked[0]

        out = {pair: 0.0 for pair in self.universe}
        for rank, direction in [(r, 1.0) for r in LONG_RANKS] + [(r, -1.0) for r in SHORT_RANKS]:
            ccy = ranked[rank - 1]
            if ccy == "USD":
                continue  # unfunded slot
            pair, sign = PAIRS[ccy]
            out[pair] = float(direction * sign * LEG_WEIGHT)
        return out
