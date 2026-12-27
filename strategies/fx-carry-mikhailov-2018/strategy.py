"""G10 currency carry trade (high-rate minus low-rate).

Paper: Mikhailov, A. Yu. (2018), "The Yield of the Carry Trade Strategy",
Finance: Theory and Practice 22(3), 52-63.
doi:10.26794/2587-5671-2018-22-3-52-63

Rules (meta.json "rules"):
1. The ranking covers ten currencies: USD, EUR, GBP, AUD, NZD, JPY, CHF, CAD,
   NOK and SEK.
2. At each month-end (last session of the month), read each pair's annual
   interest-rate difference (base rate minus quote rate) on that date.
3. Express each currency's rate relative to the US dollar: for EUR_USD, GBP_USD,
   AUD_USD and NZD_USD it is the pair's difference; for USD_JPY, USD_CHF,
   USD_CAD, USD_NOK and USD_SEK it is minus the pair's difference; for USD it is
   zero.
4. Rank the ten currencies by this value. The three highest form the long leg
   and the three lowest form the short leg. Ties are broken alphabetically by
   currency code.
5. Each selected non-dollar currency gets a position worth one third of NAV:
   positive for the long leg, negative for the short leg, measured in the
   foreign currency. So for a USD_XXX pair the pair weight has the opposite sign
   (being long JPY means a negative USD_JPY weight).
6. If USD is in either leg, it needs no position of its own: it is the currency
   the other positions are financed in or held against. All unselected pairs have
   zero weight.
7. Gross exposure is therefore at most 2 times NAV. Positions are held until the
   next month-end rebalance.

Implementation notes
* There is one ranking, sorted from highest to lowest rate, with equal rates in
  alphabetical order of currency code. The long leg is its first three entries
  and the short leg its last three.
* The ranking needs all ten currencies. If the rate difference of any pair is
  missing or not finite on the decision date, nothing is held.
* The engine's one forced initial decision is not a month-end. The same ranking
  is applied to the rates known on that date.
* The signal uses only ctx.carry, so a short price window is enough.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

# Pairs quoted as XXX_USD: the foreign currency is the base.
USD_QUOTE_PAIRS = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD"]
# Pairs quoted as USD_XXX: the foreign currency is the quote.
USD_BASE_PAIRS = ["USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"]
LEG_SIZE = 3
POSITION = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = USD_QUOTE_PAIRS + USD_BASE_PAIRS
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        rates: dict[str, float] = {"USD": 0.0}
        # currency -> (pair, sign of the pair weight when long the currency)
        legs: dict[str, tuple[str, float]] = {}
        for pair in self.universe:
            diff = ctx.carry.get(pair)
            if diff is None or not math.isfinite(diff):
                return {}
            base, quote = pair.split("_")
            currency, sign = (base, 1.0) if quote == "USD" else (quote, -1.0)
            rates[currency] = sign * float(diff)
            legs[currency] = (pair, sign)

        ranking = sorted(rates, key=lambda code: (-rates[code], code))

        target = {pair: 0.0 for pair in self.universe}
        for side, selected in ((1.0, ranking[:LEG_SIZE]), (-1.0, ranking[-LEG_SIZE:])):
            for currency in selected:
                if currency == "USD":
                    continue
                pair, sign = legs[currency]
                target[pair] = side * sign * POSITION
        return target
