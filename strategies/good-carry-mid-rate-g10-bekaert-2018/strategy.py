"""G10 dollar carry.

Paper: Bekaert, G. and Panayotov, G. (2020), "Good Carry, Bad Carry", Journal of
Financial and Quantitative Analysis. doi:10.1017/s0022109019000887

Rules (meta.json "rules"):
1. The universe is the nine non-dollar G10 currencies (EUR, GBP, AUD, NZD, JPY,
   CHF, CAD, NOK, SEK), each held against the USD. Being long a foreign currency
   means a positive weight in EUR_USD, GBP_USD, AUD_USD and NZD_USD, and a
   negative weight in USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK.
2. On the last session of each month, take for each of the nine currencies its
   interest rate minus the US dollar rate, and average the nine differences with
   equal weights. For pairs quoted as USD_XXX, this is the negative of the pair's
   base-minus-quote rate difference.
3. If the average is positive, go long all nine foreign currencies against the
   USD, each with an absolute weight of 1/9. If it is negative, go short all nine
   with the same weights. The dollar itself gets no separate position, and gross
   exposure is 100% of NAV. If the average is exactly zero, hold nothing (our
   choice).
4. Hold the positions for one month. At the next month-end, recompute the signal
   and reset every position to an absolute weight of 1/9.

Implementation notes
* ctx.carry[pair] is r(base) - r(quote), so the foreign-minus-USD difference is
  the carry itself for XXX_USD pairs and its negative for USD_XXX pairs.
* The rules need all nine differences. If any is missing or not finite, nothing
  is held until the next decision. This is the simplest reading of the rules; the
  extraction note's alternative (average and weight only the available
  currencies) is not used.
* The signal uses only the rates, so no price history is needed (lookback = 1).
* The engine's one forced initial decision is not a month-end; the same signal is
  applied to the rates known on that date.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

# +1 if the foreign currency is the base (XXX_USD), -1 if it is the quote (USD_XXX).
DIRECTION = {
    "EUR_USD": 1.0,
    "GBP_USD": 1.0,
    "AUD_USD": 1.0,
    "NZD_USD": 1.0,
    "USD_JPY": -1.0,
    "USD_CHF": -1.0,
    "USD_CAD": -1.0,
    "USD_NOK": -1.0,
    "USD_SEK": -1.0,
}
SLICE = 1.0 / len(DIRECTION)


class Strategy(BaseStrategy):
    universe = list(DIRECTION)
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if any(pair not in ctx.carry for pair in DIRECTION):
            return {}
        diffs = [sign * float(ctx.carry[pair]) for pair, sign in DIRECTION.items()]
        if not all(math.isfinite(d) for d in diffs):
            return {}

        average = math.fsum(diffs) / len(diffs)
        if average == 0.0:
            return {}
        side = 1.0 if average > 0.0 else -1.0
        return {pair: side * sign * SLICE for pair, sign in DIRECTION.items()}
