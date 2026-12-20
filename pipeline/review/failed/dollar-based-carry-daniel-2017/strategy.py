"""G10 dollar-based carry (sign of the rate differential against USD).

Paper: Daniel, K., Hodrick, R. J. and Lu, Z. (2017), "The Carry Trade: Risks
and Drawdowns", Critical Finance Review. doi:10.1561/104.00000051

Rules (meta.json "rules"):
1. Universe: the nine USD pairs EUR_USD, GBP_USD, AUD_USD, NZD_USD, USD_JPY,
   USD_CHF, USD_CAD, USD_NOK, USD_SEK.
2. At each month-end session, read each pair's annual interest-rate difference
   (base rate minus quote rate).
3. Express each pair as a foreign-minus-USD differential: for pairs where USD is
   the quote (EUR_USD, GBP_USD, AUD_USD, NZD_USD), the differential is base minus
   quote; for pairs where USD is the base (USD_JPY, USD_CHF, USD_CAD, USD_NOK,
   USD_SEK), it is the negative of base minus quote.
4. If the foreign-minus-USD differential is positive, hold the foreign currency
   long: a long position in USD-quote pairs, a short position in USD-base pairs.
   If it is negative, hold the opposite position. If it is exactly zero, set the
   weight to 0.
5. Each of the nine currencies gets an absolute weight of 1/9 of NAV, so gross
   exposure is 1.0. The long and short legs are not forced to balance, so the
   portfolio can have a net dollar exposure.
6. Hold until the next month-end rebalance and then recompute.

Implementation notes
* The rate difference is ctx.carry[pair] = r(base) - r(quote), known at the
  decision date. Rules 3-4 reduce to weight = sign(ctx.carry[pair]) / 9 for
  every pair; the code spells out the foreign-minus-USD step for clarity.
* If ctx.carry lacks a pair (or it is not finite), the rules cannot be applied
  and the portfolio holds nothing until the next decision.
* The engine's forced first decision is not a month-end; the same rule applies
  there. Signals use only ctx.carry, so prices are not read.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

USD_QUOTE = ("EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD")
USD_BASE = ("USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK")
PAIRS = USD_QUOTE + USD_BASE
WEIGHT = 1.0 / 9.0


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
    lookback = 22

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        carry = ctx.carry
        out: dict[str, float] = {}
        for pair in PAIRS:
            if pair not in carry:
                return {t: 0.0 for t in PAIRS}
            diff = float(carry[pair])
            if not math.isfinite(diff):
                return {t: 0.0 for t in PAIRS}
            usd_quote = pair in USD_QUOTE
            foreign_minus_usd = diff if usd_quote else -diff
            if foreign_minus_usd > 0.0:
                foreign_side = 1.0
            elif foreign_minus_usd < 0.0:
                foreign_side = -1.0
            else:
                foreign_side = 0.0
            # Long foreign = long a USD-quote pair, short a USD-base pair.
            pair_side = foreign_side if usd_quote else -foreign_side
            out[pair] = float(pair_side * WEIGHT)
        return out
