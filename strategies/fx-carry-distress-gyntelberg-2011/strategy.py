"""G10 FX carry basket (distress tail-risk study).

Paper: Gyntelberg, J. and Schrimpf, A. (2011), "FX strategies in periods of
distress", BIS Quarterly Review, December 2011.
https://econpapers.repec.org/article/bisbisqtr/1112e.htm

Rules (meta.json "rules"):
1. Universe: nine non-USD G10 currencies (EUR, GBP, AUD, NZD, JPY, CHF, CAD,
   NOK, SEK), each traded through its pair against USD.
2. At each month-end, compute each currency's interest-rate differential
   against USD, taken from the engine's annual interest-rate difference for its
   pair. For pairs quoted as USD_XXX (JPY, CHF, CAD, NOK, SEK), flip the sign so
   that a positive value means the foreign currency yields more than USD.
3. Rank the nine currencies by this differential.
4. Go long the top 3 currencies and short the bottom 3. Each position has
   weight 1/3 of NAV, so gross exposure is 2 and net exposure is about 0.
5. Express the long or short in each currency through its pair: long EUR means
   long EUR_USD, long JPY means short USD_JPY, and so on.
6. Hold until the next month-end, then re-rank and rebalance. Nothing is held
   in the three middle-ranked currencies.

Implementation notes
* ``ctx.carry[pair]`` is r(base) - r(quote). For XXX_USD pairs it is already
  r(foreign) - r(USD); for USD_XXX pairs the differential is -ctx.carry[pair].
* The pair weight is +1/3 (long currency) or -1/3 (short currency) times the
  pair's orientation: +1 for XXX_USD, -1 for USD_XXX.
* If any of the nine pairs is missing from ``ctx.carry``, the rebalance is
  skipped and current positions are kept (return None), as the extraction notes
  ask. Before any position exists this means holding nothing.
* Ties in the ranking are broken deterministically by the universe order
  (stable sort).
* Prices are not used; lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

N_SIDE = 3
POSITION = 1.0 / 3.0
# Pair -> +1 if quoted XXX_USD (USD is the quote), -1 if USD_XXX (USD is the base).
ORIENTATION = {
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

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        diffs: list[tuple[str, float]] = []
        for pair in self.universe:
            rate = ctx.carry.get(pair)
            if rate is None or not pd.notna(rate):
                return None  # skip the rebalance when any rate is missing
            diffs.append((pair, ORIENTATION[pair] * float(rate)))

        ranked = sorted(diffs, key=lambda item: item[1], reverse=True)  # stable
        longs = [pair for pair, _ in ranked[:N_SIDE]]
        shorts = [pair for pair, _ in ranked[-N_SIDE:]]

        out: dict[str, float] = {pair: 0.0 for pair in self.universe}
        for pair in longs:
            out[pair] = float(POSITION * ORIENTATION[pair])
        for pair in shorts:
            out[pair] = float(-POSITION * ORIENTATION[pair])
        return out
