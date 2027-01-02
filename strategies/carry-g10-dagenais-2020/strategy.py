"""G10 carry trade re-sorted daily: three highest rates against three lowest.

Paper: Dagenais, V. (2020), "The Carry Trade and Currency Momentum Strategies: At
the daily frequency with the monthly and daily decision intervals", M.Sc. thesis,
HEC Montreal. https://reflexion.hec.ca/docs/memoires/dagenais_veronique_m2020.pdf

Rules (meta.json "rules"):
1. The universe is the nine G10 currencies other than the US dollar (AUD, CAD,
   CHF, EUR, GBP, JPY, NOK, NZD, SEK), each held against the dollar. A long
   position in a currency is a positive weight where it is the base of the pair
   (EUR_USD, GBP_USD, AUD_USD, NZD_USD) and a negative weight where the dollar is
   the base (USD_JPY, USD_CHF, USD_CAD, USD_NOK, USD_SEK).
2. On every session, take for each currency its annual interest rate minus the US
   dollar rate as observed that day. This stands for the paper's forward discount
   against the dollar (dividing by 21 to get a daily figure does not change the
   ranking).
3. Sort the nine currencies on this difference from lowest to highest and split
   them into three groups of three. Exact ties are ordered alphabetically by
   currency code (our choice).
4. Go long the three currencies in the highest group with +1/3 of NAV each and
   short the three in the lowest group with -1/3 of NAV each (equal weights within
   each leg, 100% long and 100% short). The middle group gets zero weight.
5. Repeat the sort and reset the weights at the end of every session.

Implementation notes
* ctx.carry[pair] is r(base) - r(quote). It is used as it is for XXX_USD pairs and
  negated for USD_XXX pairs, giving r(currency) - r(USD). The same sign turns a
  position in the currency into a weight on the pair.
* The full target is returned on every session, so weights are reset daily.
* If the rate of any of the nine currencies is missing, the three groups of three
  cannot be formed and nothing is held.
* Gross exposure is six times 1/3. The floating-point value of 1/3 is slightly
  below one third, so the total does not exceed the cap of 2.
* The signal needs no price history, so lookback is 1.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

# currency code: (pair, +1 if the currency is the base, -1 if the dollar is)
CURRENCIES = {
    "AUD": ("AUD_USD", 1.0),
    "CAD": ("USD_CAD", -1.0),
    "CHF": ("USD_CHF", -1.0),
    "EUR": ("EUR_USD", 1.0),
    "GBP": ("GBP_USD", 1.0),
    "JPY": ("USD_JPY", -1.0),
    "NOK": ("USD_NOK", -1.0),
    "NZD": ("NZD_USD", 1.0),
    "SEK": ("USD_SEK", -1.0),
}
LEG_SIZE = 3
LEG_WEIGHT = 1.0 / LEG_SIZE


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
        "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
    ]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        ranked: list[tuple[float, str]] = []
        for code, (pair, sign) in CURRENCIES.items():
            carry = ctx.carry.get(pair)
            if carry is None or not math.isfinite(carry):
                return {}
            ranked.append((sign * float(carry), code))
        ranked.sort()  # lowest difference first; exact ties by currency code

        target = {pair: 0.0 for pair in self.universe}
        for _, code in ranked[:LEG_SIZE]:
            pair, sign = CURRENCIES[code]
            target[pair] = -sign * LEG_WEIGHT
        for _, code in ranked[-LEG_SIZE:]:
            pair, sign = CURRENCIES[code]
            target[pair] = sign * LEG_WEIGHT
        return target
