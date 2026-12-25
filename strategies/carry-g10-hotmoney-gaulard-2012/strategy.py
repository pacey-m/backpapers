"""High-yield currency carry (hot-money carry trade) in G10.

Paper: Gaulard, M. (2012), "The 'hot money' phenomenon in Brazil", Brazilian
Journal of Political Economy. doi:10.1590/s0101-31572012000300002
(Descriptive study; the trading rule below is our G10 translation of its
carry-trade narrative.)

Rules (meta.json "rules"):
1. Universe: nine G10 currencies against USD, traded through the pairs EUR_USD,
   GBP_USD, AUD_USD, NZD_USD, USD_JPY, USD_CHF, USD_CAD, USD_NOK, USD_SEK.
2. At each month-end session, read each pair's annual interest-rate difference
   (base minus quote). Convert it to the non-USD currency's rate minus the USD
   rate: use the difference as read for EUR_USD, GBP_USD, AUD_USD and NZD_USD,
   and its negative for USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK.
3. Rank the nine currencies by that carry value. Go long the top three
   currencies and short the bottom three.
4. Express each position through its pair, so that long currency X means long X
   against USD. For EUR_USD, GBP_USD, AUD_USD and NZD_USD, long X means a
   positive weight. For USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK, long X
   means a negative weight. Short X is the opposite.
5. Each of the six selected currencies gets an absolute weight of 0.30, so gross
   exposure is 1.8. The three middle currencies get weight 0.
6. Hold until the next month-end, then re-rank and rebalance.

Implementation notes
* Carry comes from ctx.carry on the decision date; prices are not used.
* A currency whose pair is missing from ctx.carry (or is non-finite) is left out
  of the ranking and gets weight 0. If fewer than six currencies can be ranked,
  the long and short legs would overlap, so the portfolio holds nothing.
* Ties in carry are broken deterministically by pair name.
* The engine's forced first decision (not a month-end) applies the same rule.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

USD_QUOTE = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD"]   # long X = positive weight
USD_BASE = ["USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"]  # long X = negative weight
N_LEG = 3
WEIGHT = 0.30


class Strategy(BaseStrategy):
    universe = USD_QUOTE + USD_BASE
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        carry: dict[str, float] = {}
        for pair in self.universe:
            value = ctx.carry.get(pair)
            if value is None or not math.isfinite(float(value)):
                continue
            carry[pair] = float(value) if pair in USD_QUOTE else -float(value)

        out = {pair: 0.0 for pair in self.universe}
        if len(carry) < 2 * N_LEG:
            return out

        ranked = sorted(carry, key=lambda p: (-carry[p], p))
        for pair in ranked[:N_LEG]:
            out[pair] = WEIGHT if pair in USD_QUOTE else -WEIGHT
        for pair in ranked[-N_LEG:]:
            out[pair] = -WEIGHT if pair in USD_QUOTE else WEIGHT
        return out
