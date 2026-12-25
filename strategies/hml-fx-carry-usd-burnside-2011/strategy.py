"""Forward premium carry: high-rate minus low-rate G10 currencies vs USD.

Paper: Burnside, C. (2011), "The Cross Section of Foreign Currency Risk Premia
and Consumption Growth Risk: Comment", American Economic Review 101(7),
3456-3476. doi:10.1257/aer.101.7.3456

Rules (meta.json "rules"):
1. Universe: nine G10 pairs, each representing one foreign currency against
   USD: EUR_USD, GBP_USD, AUD_USD, NZD_USD, USD_JPY, USD_CHF, USD_CAD,
   USD_NOK, USD_SEK.
2. At each month-end decision date, read each pair's annual interest-rate
   difference and convert it to the foreign currency's rate minus the USD
   rate. For pairs with USD as base (USD_JPY, USD_CHF, USD_CAD, USD_NOK,
   USD_SEK) the foreign currency is the quote, so flip the sign of the
   engine's base-minus-quote difference.
3. Rank the nine foreign currencies by this carry (foreign rate minus USD rate).
4. Take the top 3 currencies as longs. Hold a long foreign-currency position
   in each: long EUR_USD, GBP_USD, AUD_USD or NZD_USD, but short USD_JPY,
   USD_CHF, USD_CAD, USD_NOK or USD_SEK.
5. Take the bottom 3 currencies as shorts, with each short foreign-currency
   position done in the opposite direction.
6. Each position has a weight of magnitude 1/3, so the long book is 100% and
   the short book is 100% of NAV, giving gross exposure 2. Pair weights carry
   the sign needed for the intended foreign-currency direction.
7. Hold until the next month-end, then re-rank and rebalance. The middle three
   currencies get weight 0.

Implementation notes
* ctx.carry[pair] is r(base) - r(quote). Foreign-minus-USD carry is
  +carry for X_USD pairs and -carry for USD_X pairs; the pair weight is
  +w (X_USD) or -w (USD_X) for a long foreign-currency position of size w.
* The rules rank all nine currencies, so if any pair's carry is missing or
  not finite on a decision date the strategy holds nothing (returns {}),
  as the contract advises; this is the simplest reading of the extraction
  note "hold the prior weights or stay flat".
* Ties in carry are broken deterministically by ticker name.
* Signals use only ctx.carry; prices are not needed, so lookback is small.
* The engine's forced first decision is not a month-end; the same ranking
  is applied there.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

USD_QUOTE = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD"]
USD_BASE = ["USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"]
N_SIDE = 3
POSITION = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = USD_QUOTE + USD_BASE
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        foreign_carry: dict[str, float] = {}
        for pair in self.universe:
            raw = ctx.carry.get(pair)
            if raw is None or not math.isfinite(float(raw)):
                return {}
            sign = 1.0 if pair in USD_QUOTE else -1.0
            foreign_carry[pair] = sign * float(raw)

        ranked = sorted(self.universe, key=lambda p: (-foreign_carry[p], p))
        longs = ranked[:N_SIDE]
        shorts = ranked[-N_SIDE:]

        out: dict[str, float] = {pair: 0.0 for pair in self.universe}
        for pair in longs:
            out[pair] = POSITION if pair in USD_QUOTE else -POSITION
        for pair in shorts:
            out[pair] = -POSITION if pair in USD_QUOTE else POSITION
        return out
