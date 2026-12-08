"""G10 currency carry (crowded carry study).

Paper: Zamani, R. and Goyal, P. (2026), "Crowded Carry: Crash Risk in Currency
and Crypto Markets", SSRN Working Paper. doi:10.2139/ssrn.7731319

Rules (meta.json "rules"):
1. Universe: the nine G10 currencies against USD, traded through the pairs
   EUR_USD, GBP_USD, AUD_USD, NZD_USD, USD_JPY, USD_CHF, USD_CAD, USD_NOK and
   USD_SEK.
2. At the last session of each month, read each pair's annual interest-rate
   difference (base-currency rate minus quote-currency rate) on that date.
   Convert it into the foreign currency's carry against USD: for XXX_USD pairs
   the carry is the difference as given; for USD_XXX pairs it is the negative
   of the difference.
3. Rank the nine foreign currencies by this carry.
4. Long leg: go long the three highest-carry currencies against USD, each at
   +1/6 of NAV. For an XXX_USD pair this is a long pair position; for a
   USD_XXX pair it is a short pair position.
5. Short leg: go short the three lowest-carry currencies against USD, each at
   -1/6 of NAV (a short XXX_USD pair, or a long USD_XXX pair).
6. The remaining three currencies get weight 0. Gross exposure is 1. The USD
   exposure nets to roughly zero, so the portfolio is a high-minus-low carry
   spread.
7. Hold the positions until the next month-end rebalance. Ties in carry are
   broken alphabetically by pair name.

Implementation notes
* Carry comes from ctx.carry[pair] = r(base) - r(quote) on the decision date.
  A currency whose pair is missing from ctx.carry (or not finite) is dropped
  from the ranking.
* Legs: 3 currencies per leg when at least six currencies are ranked; with
  fewer than six, floor(n/3) per leg. Each leg sums to 0.5 in absolute value
  (1/6 per currency with the full nine). If no leg can be formed, hold nothing.
* Ties: all currencies are put in one order (carry descending, then pair name
  ascending); the first k are the long leg and the last k the short leg.
* The engine's forced first decision (not a month-end) rebalances immediately
  with the carry known on that date. Prices are not used by the signal.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = [
    "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
    "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
]
PER_LEG = 3
LEG_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = list(PAIRS)
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        carry: dict[str, float] = {}
        for pair in PAIRS:
            diff = ctx.carry.get(pair)
            if diff is None or not math.isfinite(float(diff)):
                continue
            # Foreign currency's carry against USD.
            carry[pair] = float(diff) if pair.endswith("_USD") else -float(diff)

        n = len(carry)
        k = PER_LEG if n >= 2 * PER_LEG else n // 3
        if k == 0:
            return {}

        ranked = sorted(carry, key=lambda p: (-carry[p], p))
        size = LEG_GROSS / k
        out: dict[str, float] = {}
        for pair in ranked[:k]:
            # Long the foreign currency: + on XXX_USD, - on USD_XXX.
            out[pair] = size if pair.endswith("_USD") else -size
        for pair in ranked[-k:]:
            # Short the foreign currency: - on XXX_USD, + on USD_XXX.
            out[pair] = -size if pair.endswith("_USD") else size
        return {p: float(w) for p, w in out.items()}
