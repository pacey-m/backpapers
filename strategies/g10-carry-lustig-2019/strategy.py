"""G10 currency carry sorted on short-term interest rates.

Paper: Stathopoulos, A., Verdelhan, A. and Lustig, H. N. (2019), "Nominal
Exchange Rate Stationarity and Long-Term Bond Returns", American Economic Review
109(12), 4142-4177 (published as "The Term Structure of Currency Carry Trade
Risk Premia").

Rules (meta.json "rules"):
1. The universe is nine foreign currencies against the US dollar: EUR, GBP, AUD,
   NZD (traded as XXX_USD) and JPY, CHF, CAD, NOK, SEK (traded as USD_XXX).
2. On the last session of each month, read each pair's annual interest-rate
   difference as of that date and express it as the foreign currency's short rate
   minus the US dollar rate: use it as given for EUR_USD, GBP_USD, AUD_USD and
   NZD_USD, and reverse its sign for USD_JPY, USD_CHF, USD_CAD, USD_NOK and
   USD_SEK.
3. Rank the nine currencies by this foreign-minus-dollar rate difference. Break
   exact ties alphabetically by currency code.
4. Go long the three highest-ranked currencies and short the three lowest-ranked,
   each with an absolute weight of one third of NAV (long leg 100%, short leg
   100%, gross exposure 200%). The middle three get zero weight.
5. Being long a currency means a positive weight on XXX_USD or a negative weight
   on USD_XXX. Being short it means the opposite sign.
6. Hold the positions until the next month-end. If fewer than six currencies have
   a rate available, hold no position.

Implementation notes
* ctx.carry[pair] is r(base) - r(quote), so the sign that turns it into foreign
  minus dollar (+1 for XXX_USD, -1 for USD_XXX) is also the sign of the weight
  that is long the foreign currency.
* Ties: currencies are ordered by rate difference (highest first), then by code
  (A to Z), so of two tied currencies the alphabetically earlier ranks higher.
* If six to eight currencies have a rate, the top and bottom three of those
  available are traded.
* The engine's forced initial decision is not necessarily a month-end; the rates
  known on that date are used.
* No price history is used; lookback is just a small positive number.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

# currency code: (pair, sign that makes the pair "long the foreign currency")
CURRENCIES = {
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
LEG_SIZE = 3
WEIGHT = 1.0 / LEG_SIZE
MIN_CURRENCIES = 6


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
        diffs: dict[str, float] = {}
        for code, (pair, sign) in CURRENCIES.items():
            carry = ctx.carry.get(pair)
            if carry is not None and math.isfinite(carry):
                diffs[code] = sign * float(carry)

        if len(diffs) < MIN_CURRENCIES:
            return {}

        ranked = sorted(diffs, key=lambda code: (-diffs[code], code))
        target = {pair: 0.0 for pair in self.universe}
        for code in ranked[:LEG_SIZE]:
            pair, sign = CURRENCIES[code]
            target[pair] = sign * WEIGHT
        for code in ranked[-LEG_SIZE:]:
            pair, sign = CURRENCIES[code]
            target[pair] = -sign * WEIGHT
        return target
