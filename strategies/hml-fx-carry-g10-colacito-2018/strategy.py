"""G10 HML-FX carry portfolio (high-minus-low interest rate currencies).

Paper: Colacito, R., Croce, M. M., Gavazzoni, F. and Ready, R. (2018),
"Currency Risk Factors in a Recursive Multicountry Economy", The Journal of
Finance. doi:10.1111/jofi.12720

Rules (meta.json "rules"):
1. Universe: the 10 G10 currencies (USD, EUR, JPY, GBP, CHF, CAD, AUD, NZD,
   NOK, SEK), traded through the 9 USD pairs listed in instruments.
2. At each month-end, read each pair's annual interest-rate difference (base
   minus quote) on the decision date. Convert it to the currency's rate
   relative to USD: for pairs with USD as quote (EUR_USD, GBP_USD, AUD_USD,
   NZD_USD) it equals the difference; for pairs with USD as base (USD_JPY,
   USD_CHF, USD_CAD, USD_NOK, USD_SEK) it equals minus the difference. USD has
   a relative rate of 0.
3. Rank the 10 currencies by this relative rate. Long the top 3 and short the
   bottom 3, each with weight 1/3 of NAV in currency terms.
4. Translate to pair weights. A long currency whose pair has it as base gets
   +1/3, and one that is the quote gets -1/3. A short currency gets the
   opposite sign. If USD is among the 6 selected currencies, it has no pair of
   its own, so skip its leg. This leaves a net USD position and gross exposure
   of at most 2.
5. Pairs of unselected currencies get weight 0. Hold until the next month-end
   rebalance.

Implementation notes
* Rates come from ctx.carry[pair] = r(base) - r(quote), known on the decision
  date. If any pair is missing or not finite, the ranking cannot be made and
  the strategy holds nothing (returns {}).
* Ties in the relative rate are broken deterministically by currency code
  (alphabetical order).
* Weights stay at exactly 1/3 per leg; when USD is selected its leg is simply
  dropped and the remaining legs are not renormalised.
* The engine's forced first decision (not a month-end) applies the same rule.
* Prices are not used; lookback is kept small.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

N_LEGS = 3
LEG_WEIGHT = 1.0 / 3.0

# currency -> (pair, sign of the pair weight that makes the portfolio long that currency)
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
        rates: dict[str, float] = {"USD": 0.0}
        for ccy, (pair, sign) in PAIRS.items():
            diff = ctx.carry.get(pair)
            if diff is None or not math.isfinite(float(diff)):
                return {}
            # sign is +1 when USD is the quote, -1 when USD is the base
            rates[ccy] = sign * float(diff)

        ranked = sorted(rates, key=lambda c: (-rates[c], c))
        longs = ranked[:N_LEGS]
        shorts = ranked[-N_LEGS:]

        out = {t: 0.0 for t in self.universe}
        for ccy in longs:
            if ccy in PAIRS:
                pair, sign = PAIRS[ccy]
                out[pair] = sign * LEG_WEIGHT
        for ccy in shorts:
            if ccy in PAIRS:
                pair, sign = PAIRS[ccy]
                out[pair] = -sign * LEG_WEIGHT
        return out
