"""G10 FX 3-month cross-sectional momentum against the US dollar.

Paper: Gyntelberg, J. and Schrimpf, A. (2011), "FX strategies in periods of
distress", BIS Quarterly Review, December 2011.

Rules (meta.json "rules"):
1. Universe: the nine G10 currencies against USD, using the pairs EUR_USD,
   GBP_USD, AUD_USD, NZD_USD, USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK.
2. On the last weekday session of each month, compute each currency's value
   against USD over the past 63 weekdays (about 3 months) as the log change of
   the pair price. For EUR, GBP, AUD and NZD (pairs XXX_USD), the currency
   return is the log change of the pair. For JPY, CHF, CAD, NOK and SEK (pairs
   USD_XXX), it is minus the log change of the pair.
3. Rank the nine currencies by this return. Go long the top 3 and short the
   bottom 3 currencies, with equal weights of 0.30 of NAV per currency (gross
   exposure 1.8). The middle 3 get weight 0.
4. Express each position through its pair. Long currency X means a weight of
   +0.30 in XXX_USD or -0.30 in USD_XXX. Short currency X means the opposite sign.
5. Hold until the next month-end rebalance, when the ranking is recomputed and
   targets are reset. The portfolio is always invested in 6 positions, so it is
   never flat.

Implementation notes
* The 63-weekday log change uses the decision date's close and the close 63
  sessions earlier (64 rows); lookback = 70 leaves a small margin.
* Ties in the ranking are broken by the pair order of the universe list (the
  earlier pair ranks higher).
* The engine guarantees complete prices; as a defensive guard only, a pair with
  a non-finite or non-positive price is left out of the ranking, and if fewer
  than six currencies can be ranked the portfolio holds nothing.
* Rollover (carry) and trading costs are charged by the engine; the signal uses
  spot prices only, as the rules say.
* The engine's forced first decision is not a month-end; the same ranking is
  applied there.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LOOKBACK_SESSIONS = 63
N_SIDE = 3
WEIGHT = 0.30
USD_BASE = {"USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"}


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
    lookback = 70

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < LOOKBACK_SESSIONS + 1:
            return {}
        last = prices.iloc[-1]
        past = prices.iloc[-1 - LOOKBACK_SESSIONS]

        ranked: list[tuple[float, int, str]] = []
        for i, pair in enumerate(self.universe):
            p1, p0 = float(last[pair]), float(past[pair])
            if not (math.isfinite(p1) and math.isfinite(p0)) or p1 <= 0.0 or p0 <= 0.0:
                continue
            change = math.log(p1 / p0)
            strength = -change if pair in USD_BASE else change
            ranked.append((-strength, i, pair))

        if len(ranked) < 2 * N_SIDE:
            return {}
        ranked.sort()  # strongest first; ties by universe order

        out = {pair: 0.0 for pair in self.universe}
        for _, _, pair in ranked[:N_SIDE]:
            out[pair] = -WEIGHT if pair in USD_BASE else WEIGHT
        for _, _, pair in ranked[-N_SIDE:]:
            out[pair] = WEIGHT if pair in USD_BASE else -WEIGHT
        return out
