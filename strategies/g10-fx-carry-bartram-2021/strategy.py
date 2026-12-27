"""G10 currency carry: long three high yielders, short three low yielders.

Paper: Bartram, S. M., Lohre, H., Pope, P. F. and Ranganathan, A. (2021),
"Navigating the Factor Zoo Around the World: An Institutional Investor
Perspective", Journal of Business Economics. doi:10.1007/s11573-021-01035-y

Rules (meta.json "rules"):
1. The universe is the nine non-USD G10 currencies (EUR, JPY, GBP, CHF, CAD,
   AUD, NZD, NOK, SEK), each traded as its pair against USD: EUR_USD, GBP_USD,
   AUD_USD, NZD_USD, USD_JPY, USD_CHF, USD_CAD, USD_NOK, USD_SEK.
2. On the last session of each month, read each pair's annual interest-rate
   difference and express it as the foreign currency's rate minus the US dollar
   rate. For EUR_USD, GBP_USD, AUD_USD and NZD_USD the foreign currency is the
   base of the pair. For USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK it is
   the quote currency, so the sign of the base-minus-quote difference is
   reversed.
3. Rank the nine foreign currencies by this difference, from highest to lowest.
   The US dollar itself is not ranked. Ties are broken alphabetically by
   currency code, the earlier code ranking higher.
4. Go long the three highest-ranked currencies against USD and short the three
   lowest-ranked currencies against USD, each with an absolute weight of one
   third of NAV (100% long, 100% short, gross exposure 200%). The middle three
   get zero weight.
5. The sign of each pair weight follows its quoting convention: a long position
   in a foreign currency is a positive weight in XXX_USD and a negative weight
   in USD_XXX. A short position is the reverse.
6. Hold until the next month-end. There is no volatility scaling, stop-loss or
   trend filter.
7. A currency with no interest-rate difference available on the decision date is
   left out of that month's ranking. If fewer than six currencies can be ranked,
   hold no positions.

Implementation notes
* ctx.carry[pair] is r(base) - r(quote), so it is used as is for XXX_USD and
  negated for USD_XXX.
* A missing or non-finite difference counts as "not available".
* The signal uses only ctx.carry; prices are not needed.
* The engine's one forced initial decision is not a month-end. The same ranking
  is applied there to the rates known on that date.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

# Foreign currency code -> (pair, sign). The sign turns the pair's base-minus-quote
# rate difference into foreign-minus-USD, and a long foreign position into the
# pair weight.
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
LEGS = 3
WEIGHT = 1.0 / LEGS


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
        target = {pair: 0.0 for pair in self.universe}

        ranking: list[tuple[float, str]] = []
        for code, (pair, sign) in CURRENCIES.items():
            carry = ctx.carry.get(pair)
            if carry is None or not math.isfinite(carry):
                continue
            # Negated difference first, so ascending order is highest rate first,
            # with ties going to the alphabetically earlier code.
            ranking.append((-sign * float(carry), code))

        if len(ranking) < 2 * LEGS:
            return target

        ranking.sort()
        for _, code in ranking[:LEGS]:
            pair, sign = CURRENCIES[code]
            target[pair] = sign * WEIGHT
        for _, code in ranking[-LEGS:]:
            pair, sign = CURRENCIES[code]
            target[pair] = -sign * WEIGHT
        return target
