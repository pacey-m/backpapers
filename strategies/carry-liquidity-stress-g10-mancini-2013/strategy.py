"""Two-by-two currency carry trade (G10 currencies against the US dollar).

Paper: Mancini, L., Ranaldo, A. and Wrampelmeyer, J. (2013), "Liquidity in the
Foreign Exchange Market: Measurement, Commonality, and Risk Premiums",
The Journal of Finance 68(5), 1805-1841. doi:10.1111/jofi.12053

Rules (meta.json "rules"):
1. Universe: the foreign currencies AUD, CAD, CHF, EUR, GBP, JPY, NZD and SEK,
   each measured against the US dollar (pairs AUD_USD, USD_CAD, USD_CHF,
   EUR_USD, GBP_USD, USD_JPY, NZD_USD, USD_SEK). The dollar is the base of
   comparison and is not itself ranked.
2. On the last session of each month, compute for each foreign currency its
   interest-rate differential: the foreign short-term rate minus the US rate, as
   known on that date. For pairs quoted XXX_USD this is the pair's rate
   difference; for pairs quoted USD_XXX it is the pair's rate difference with
   the sign reversed.
3. Rank the eight currencies by this differential. Go long the two foreign
   currencies with the largest differential and short the two with the smallest,
   regardless of the sign of the differentials. No liquidity, volatility or
   trend filter is applied.
4. Weight the two currencies on each side equally: each long currency is +50% of
   NAV and each short currency -50%, for gross exposure of 200% and no net
   position in the foreign-currency basket. The other four currencies get zero.
   In pair terms, being long a currency quoted USD_XXX means a negative weight
   on that pair, and being short it means a positive weight.
5. Hold the positions for one month, until the next month-end re-ranking.

Implementation notes
* The differential comes from ctx.carry, r(base) - r(quote). Prices are not used.
* Ties are broken by currency code in alphabetical order, on both the long and
  the short side. A currency already chosen as a long cannot also be a short.
* The rules rank all eight currencies, so if any of the eight rates is missing
  (or not finite) on the decision date, no position is held. This also covers
  the extraction note's case of fewer than four available rates.
* The engine's one forced initial decision is not a month-end; the same ranking
  is applied there.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

# currency: (pair, sign that turns a position in the currency into a pair weight)
PAIRS = {
    "AUD": ("AUD_USD", 1.0),
    "CAD": ("USD_CAD", -1.0),
    "CHF": ("USD_CHF", -1.0),
    "EUR": ("EUR_USD", 1.0),
    "GBP": ("GBP_USD", 1.0),
    "JPY": ("USD_JPY", -1.0),
    "NZD": ("NZD_USD", 1.0),
    "SEK": ("USD_SEK", -1.0),
}
PER_SIDE = 2
SIDE_WEIGHT = 0.50


class Strategy(BaseStrategy):
    universe = [
        "AUD_USD",
        "EUR_USD",
        "GBP_USD",
        "NZD_USD",
        "USD_CAD",
        "USD_CHF",
        "USD_JPY",
        "USD_SEK",
    ]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {pair: 0.0 for pair in self.universe}

        # Foreign rate minus US rate for each currency.
        diff: dict[str, float] = {}
        for currency, (pair, sign) in PAIRS.items():
            rate_gap = ctx.carry.get(pair)
            if rate_gap is None or not math.isfinite(rate_gap):
                return target
            diff[currency] = sign * float(rate_gap)

        longs = sorted(diff, key=lambda c: (-diff[c], c))[:PER_SIDE]
        rest = [c for c in diff if c not in longs]
        shorts = sorted(rest, key=lambda c: (diff[c], c))[:PER_SIDE]

        for currency in longs:
            pair, sign = PAIRS[currency]
            target[pair] = sign * SIDE_WEIGHT
        for currency in shorts:
            pair, sign = PAIRS[currency]
            target[pair] = -sign * SIDE_WEIGHT
        return target
