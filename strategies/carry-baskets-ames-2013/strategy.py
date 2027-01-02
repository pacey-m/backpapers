"""Currency carry trade: high minus low interest rate baskets.

Paper: Ames, M., Bagnarosa, G. and Peters, G. W. (2013), "Reinvestigating the
Uncovered Interest Rate Parity Puzzle via Analysis of Multivariate Tail
Dependence in Currency Carry Trades", arXiv:1303.4314.

Rules (meta.json "rules"):
1. Take the point of view of a US dollar investor. The currencies ranked are
   EUR, GBP, AUD, NZD, JPY, CHF, CAD, NOK and SEK, each held through its pair
   against USD; USD is the reference and is not ranked.
2. Decide on the last session of each month and hold the positions for one
   month, until the next month-end decision.
3. On the decision date, compute each currency's annual interest-rate
   difference against the US dollar (foreign rate minus US rate), using that
   date's rate difference of its pair, with the sign reversed for pairs quoted
   as USD_XXX. This stands in for the paper's ratio of the one-month forward
   price to the spot price.
4. Sort the currencies by this difference from highest to lowest. Each basket
   holds one fifth of the n currencies with data, rounded to the nearest whole
   number with a minimum of one (2 currencies when n = 9) (our choice of
   rounding). Ties are broken alphabetically by currency code (our choice). The
   high-rate basket is the top of the sort.
5. Go long the currencies of the high-rate basket against the US dollar,
   equally weighted, with a total notional of 100% of NAV (our choice of
   weighting and size): long the pair for XXX_USD, short the pair for USD_XXX.
6. Go short against the US dollar the currencies of the low-rate basket (the
   bottom of the sort), equally weighted, with a total notional of 100% of NAV
   (our choice of weighting and size): short the pair for XXX_USD, long the
   pair for USD_XXX.
7. All other pairs have zero weight. Baskets are formed again at each
   month-end, with no filter, stop or tail-risk adjustment.

Implementation notes
* ctx.carry[pair] is r(base) - r(quote), so the foreign-minus-US difference is
  +carry for XXX_USD and -carry for USD_XXX. The pair weight is the currency
  weight times the same sign.
* A currency has data if its pair has both a price and a rate difference on the
  decision date. With fewer than two such currencies nothing is held.
* "Rounded to the nearest whole number" is floor(n / 5 + 0.5).
* The engine's forced initial decision (not a month-end) forms the baskets from
  the data of that date.
* No price history is needed beyond the decision date.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

# currency code: (pair, sign of the pair weight for a long position in the currency)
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
BASKET_FRACTION = 5
LEG_NOTIONAL = 1.0


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
        "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
    ]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        differences: dict[str, float] = {}
        for code, (pair, sign) in CURRENCIES.items():
            rate = ctx.carry.get(pair)
            if rate is None or not math.isfinite(rate) or not math.isfinite(close[pair]):
                continue
            differences[code] = sign * float(rate)

        count = len(differences)
        if count < 2:
            return {}

        ranked = sorted(differences, key=lambda code: (-differences[code], code))
        size = max(1, math.floor(count / BASKET_FRACTION + 0.5))

        target: dict[str, float] = {}
        for basket, direction in ((ranked[:size], 1.0), (ranked[-size:], -1.0)):
            for code in basket:
                pair, sign = CURRENCIES[code]
                target[pair] = direction * sign * LEG_NOTIONAL / size
        return target
