"""G10 currency carry basket (proxy for Asia-Pacific carry trades).

Paper: Pavlova, I. and De Boyrie, M. E. (2015), "Carry Trades and Sovereign CDS
Spreads: Evidence from Asia-Pacific Markets", Journal of Futures Markets 35(11),
1067-1087. doi:10.1002/fut.21694

Rules (meta.json "rules"):
1. Universe: nine pairs, with the USD as the common leg: EUR_USD, GBP_USD,
   AUD_USD, NZD_USD, USD_JPY, USD_CHF, USD_CAD, USD_NOK, USD_SEK.
2. At each month-end, read each pair's annual interest-rate difference (base
   minus quote) on the decision date.
3. Convert each pair to a currency-versus-USD yield. For pairs with USD as
   quote, use the difference. For pairs with USD as base, use the negative of
   the difference. A higher value means a higher-yielding currency than the USD.
4. Rank the nine currencies by this yield. Go long the top 3 currencies against
   the USD and short the bottom 3 against the USD.
5. For a pair with the currency as base, the long position is a positive weight
   on the pair. For a pair with USD as base, the long position is a negative
   weight on the pair.
6. Weights: 1/3 of NAV per leg, so gross exposure is 2 (long 1, short 1 in
   currency terms). The middle 3 currencies get weight 0.
7. Hold until the next month-end, then re-rank and rebalance.

Implementation notes
* Interest-rate differences come from ctx.carry (r(base) - r(quote), known on
  the decision date). If any of the nine pairs is missing from ctx.carry, the
  ranking cannot be formed and the strategy holds nothing that month (simplest
  reading).
* Ties in yield are broken by the pair order of the universe list (a stable
  sort on descending yield: earlier pairs rank higher).
* Prices are not used for the signal; lookback is kept small.
* The engine's forced first decision is not a month-end; the same ranking is
  applied there.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

N_LEG = 3
LEG_WEIGHT = 1.0 / 3.0
USD_QUOTE = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD"]
USD_BASE = ["USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"]


class Strategy(BaseStrategy):
    universe = USD_QUOTE + USD_BASE
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        yields: list[tuple[str, float]] = []
        for pair in self.universe:
            diff = ctx.carry.get(pair)
            if diff is None or not math.isfinite(float(diff)):
                return {}
            y = float(diff) if pair in USD_QUOTE else -float(diff)
            yields.append((pair, y))

        # Stable sort on descending yield: ties keep universe order.
        ranked = sorted(yields, key=lambda item: -item[1])
        longs = [p for p, _ in ranked[:N_LEG]]
        shorts = [p for p, _ in ranked[-N_LEG:]]

        out: dict[str, float] = {p: 0.0 for p in self.universe}
        for pair in longs:
            out[pair] = LEG_WEIGHT if pair in USD_QUOTE else -LEG_WEIGHT
        for pair in shorts:
            out[pair] = -LEG_WEIGHT if pair in USD_QUOTE else LEG_WEIGHT
        return out
