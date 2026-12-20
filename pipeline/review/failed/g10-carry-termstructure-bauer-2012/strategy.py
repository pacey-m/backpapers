"""G10 currency carry from interest-rate differentials.

Paper: Bauer, G. H. and Diez de los Rios, A. (2012), "An International Dynamic
Term Structure Model with Economic Restrictions and Unspanned Risks", Bank of
Canada Staff Working Paper 2012-5. doi:10.34989/swp-2012-5

Rules (meta.json "rules"):
1. Universe: the nine USD pairs EUR_USD, GBP_USD, AUD_USD, NZD_USD, USD_JPY,
   USD_CHF, USD_CAD, USD_NOK, USD_SEK.
2. At each month-end session, read each pair's annual interest-rate difference
   (base rate minus quote rate).
3. Express every currency's carry against USD as foreign-currency rate minus
   USD rate. For pairs quoted as FOREIGN_USD this is the pair's own difference.
   For pairs quoted as USD_FOREIGN it is the negative of the pair's difference.
4. Rank the nine foreign currencies by this carry.
5. Go long the foreign currency for the top 3 ranked currencies. For a
   FOREIGN_USD pair this is a long position in the pair. For a USD_FOREIGN pair
   this is a short position in the pair.
6. Go short the foreign currency for the bottom 3 ranked currencies, using the
   opposite pair positions to those above.
7. Each of the six legs has weight 0.25 in absolute value, so gross exposure is
   1.5 and net exposure is roughly zero. The 3 middle currencies have weight 0.
8. Hold until the next month-end, then re-rank and rebalance.

Implementation notes
* The interest-rate difference is ``ctx.carry[pair]`` = r(base) - r(quote),
  known on the decision date. Prices are not used, so ``weights`` does constant
  work (nine lookups and one sort of nine items).
* Currencies are ordered by carry (highest first), ties broken alphabetically
  by pair name; the first three are long, the last three short.
* If any pair's carry is missing or not finite, the strategy holds nothing
  (returns an empty portfolio) for that month.
* The engine's forced first decision is not a month-end; the same ranking is
  applied there.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = (
    "EUR_USD",
    "GBP_USD",
    "AUD_USD",
    "NZD_USD",
    "USD_JPY",
    "USD_CHF",
    "USD_CAD",
    "USD_NOK",
    "USD_SEK",
)
N_LEGS = 3
LEG_WEIGHT = 0.25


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
    lookback = 25

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        carry_map = ctx.carry
        carry: dict[str, float] = {}
        long_sign: dict[str, float] = {}
        for pair in PAIRS:
            if pair not in carry_map:
                return {}
            diff = float(carry_map[pair])
            if not math.isfinite(diff):
                return {}
            # Sign of the pair position that is long the foreign currency.
            sign = -1.0 if pair.startswith("USD_") else 1.0
            carry[pair] = sign * diff
            long_sign[pair] = sign

        ranked = sorted(PAIRS, key=lambda p: (-carry[p], p))
        out = {p: 0.0 for p in PAIRS}
        for pair in ranked[:N_LEGS]:
            out[pair] = LEG_WEIGHT * long_sign[pair]
        for pair in ranked[-N_LEGS:]:
            out[pair] = -LEG_WEIGHT * long_sign[pair]
        return out
