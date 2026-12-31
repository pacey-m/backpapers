"""Interwar currency carry trade: two high-rate minus two low-rate currencies.

Paper: Accominotti, O. and Chambers, D. (2016), "If You're So Smart: John Maynard
Keynes and Currency Speculation in the Interwar Years", The Journal of Economic
History 76(2), 342-386. doi:10.1017/s0022050716000589

Rules (meta.json "rules"):
1. The universe is the ten G10 currencies: USD, EUR, JPY, GBP, CHF, CAD, AUD,
   NZD, NOK and SEK. All of them are ranked, including the US dollar.
2. On the last session of each month, measure each currency's annual
   interest-rate difference against the US dollar (its own rate minus the dollar
   rate), which stands in for its one-month forward discount. The dollar's own
   value is zero.
3. Sort the ten currencies on this value. The high group is the two currencies
   with the largest values, and the low group is the two with the smallest.
4. Give each of the two high currencies a weight of +50% of NAV and each of the
   two low currencies -50%, so the strategy is 100% long and 100% short. In a
   USD_XXX pair the sign is reversed (long the currency means a negative pair
   weight). A selected US dollar needs no pair position of its own, and the other
   six currencies get zero.
5. Hold the positions until the next month-end, then rank again and reset the
   weights. There is no trend filter, stop or volatility scaling.

Implementation notes
* ctx.carry[pair] is r(base) - r(quote). A currency's value against the dollar is
  therefore carry[XXX_USD] for dollar-quoted pairs and -carry[USD_XXX] for
  dollar-based pairs.
* Ties are broken by the fixed order USD, EUR, JPY, GBP, CHF, CAD, AUD, NZD,
  NOK, SEK: among equal values, the earlier currency ranks higher.
* A currency with no rate on the decision date is left out of the ranking. If
  fewer than four currencies (including the dollar) can be ranked, nothing is
  held.
* With the dollar in either group, gross pair exposure is 1.5 instead of 2.0.
* The engine's one forced initial decision, before reporting starts, need not be
  a month-end; the same ranking is applied to the rates known on that date.
* No price history is used, so lookback is minimal.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

# Currencies in tie-break order, with the pair against the dollar and the sign of
# the pair weight that makes the position long the currency. USD has no pair.
CURRENCY_PAIRS: dict[str, tuple[str, float] | None] = {
    "USD": None,
    "EUR": ("EUR_USD", 1.0),
    "JPY": ("USD_JPY", -1.0),
    "GBP": ("GBP_USD", 1.0),
    "CHF": ("USD_CHF", -1.0),
    "CAD": ("USD_CAD", -1.0),
    "AUD": ("AUD_USD", 1.0),
    "NZD": ("NZD_USD", 1.0),
    "NOK": ("USD_NOK", -1.0),
    "SEK": ("USD_SEK", -1.0),
}
GROUP_SIZE = 2
CURRENCY_WEIGHT = 0.50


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
        values: dict[str, float] = {}
        for currency, leg in CURRENCY_PAIRS.items():
            if leg is None:
                values[currency] = 0.0
                continue
            pair, sign = leg
            carry = ctx.carry.get(pair)
            if carry is not None and math.isfinite(carry):
                values[currency] = sign * float(carry)

        target = {pair: 0.0 for pair in self.universe}
        if len(values) < 2 * GROUP_SIZE:
            return target

        # sorted() is stable, so ties keep the order of CURRENCY_PAIRS.
        ranked = sorted(values, key=lambda currency: -values[currency])
        sides = [(c, CURRENCY_WEIGHT) for c in ranked[:GROUP_SIZE]]
        sides += [(c, -CURRENCY_WEIGHT) for c in ranked[-GROUP_SIZE:]]

        for currency, weight in sides:
            leg = CURRENCY_PAIRS[currency]
            if leg is not None:
                pair, sign = leg
                target[pair] = sign * weight
        return target
