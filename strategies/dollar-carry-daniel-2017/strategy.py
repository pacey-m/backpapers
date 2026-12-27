"""G10 dollar carry trade.

Paper: Daniel, K., Hodrick, R. J. and Lu, Z. (2017), "The Carry Trade: Risks and
Drawdowns", Critical Finance Review. doi:10.1561/104.00000051

Rules (meta.json "rules"):
1. On the last session of each month, read for each of the nine pairs the annual
   interest-rate difference, and express it as the foreign currency's rate minus
   the US dollar rate (for pairs quoted as USD_XXX, this is the rate of XXX minus
   the US rate).
2. Compute the median of the nine foreign-minus-US rate differences.
3. If the median is above zero, go long all nine foreign currencies against the
   dollar, each with an absolute weight of 1/9: weight +1/9 on EUR_USD, GBP_USD,
   AUD_USD and NZD_USD, and -1/9 on USD_JPY, USD_CHF, USD_CAD, USD_NOK and
   USD_SEK.
4. If the median is below zero, take the exact opposite position (short all nine
   foreign currencies, long the dollar): -1/9 on the XXX_USD pairs and +1/9 on
   the USD_XXX pairs.
5. If the median is exactly zero, hold no position.
6. Gross exposure is 1.0 when invested. No volatility scaling or other leverage.
   Hold the weights until the next month-end.

Implementation notes
* ctx.carry[pair] is r(base) - r(quote). The foreign-minus-US difference is
  therefore ctx.carry for XXX_USD pairs and its negative for USD_XXX pairs.
* The rules need all nine rate differences. If any is missing or not finite,
  no position is held. The median is not taken over a subset and the remaining
  currencies are not reweighted, because the rules do not provide for that.
* The signal uses no price history, so lookback is only a small placeholder.
* The engine's one forced initial decision is not a month-end; it applies the
  same rules to the rate differences known on that date.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

# Pairs with the dollar as quote currency (long the pair = long the foreign one).
USD_QUOTE = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD"]
# Pairs with the dollar as base currency (long the pair = short the foreign one).
USD_BASE = ["USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"]
PAIRS = USD_QUOTE + USD_BASE
# +1 if a positive pair weight is long the foreign currency, -1 if it is short.
ORIENTATION = {**{p: 1.0 for p in USD_QUOTE}, **{p: -1.0 for p in USD_BASE}}
SLICE = 1.0 / len(PAIRS)


class Strategy(BaseStrategy):
    universe = list(PAIRS)
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {p: 0.0 for p in PAIRS}
        if any(p not in ctx.carry for p in PAIRS):
            return flat

        # Foreign-currency rate minus US dollar rate, per pair.
        diffs = [ORIENTATION[p] * float(ctx.carry[p]) for p in PAIRS]
        if not all(math.isfinite(d) for d in diffs):
            return flat

        median = float(np.median(diffs))
        if median > 0.0:
            side = 1.0  # long the foreign currencies, short the dollar
        elif median < 0.0:
            side = -1.0  # short the foreign currencies, long the dollar
        else:
            return flat

        return {p: side * ORIENTATION[p] * SLICE for p in PAIRS}
