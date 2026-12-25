"""G10 currency carry trade (Peso Problem paper).

Paper: Burnside, C., Eichenbaum, M., Kleshchelski, I. and Rebelo, S. (2011),
"Do Peso Problems Explain the Returns to the Carry Trade?", Review of Financial
Studies 24(3), 853-891. doi:10.1093/rfs/hhq138

Rules (meta.json "rules"):
1. Universe: the ten G10 currencies (USD, EUR, JPY, GBP, CHF, CAD, AUD, NZD,
   NOK, SEK), traded through the nine listed pairs against USD.
2. On the last weekday of each month, compute each currency's interest rate
   relative to USD using the interest-rate difference supplied for each pair
   (for USD_xxx pairs, where USD is the base, the currency's rate is the
   negative of the difference; for xxx_USD pairs, it is the pair's
   difference). The USD itself has a relative rate of 0.
3. Rank the ten currencies (including USD at 0) by interest rate relative to USD.
4. Go long the top 3 currencies and short the bottom 3, each with absolute
   weight 1/3 of NAV (total gross exposure 2.0, within the cap of 2).
   Implement each currency leg through its USD pair: long a currency means
   long xxx_USD or short USD_xxx. If USD is in the long or short group, that
   leg is implicit and needs no position, so only trade its pair
   counterparts; scale so that gross exposure stays at most 2.
5. Where USD is in a group, the weight of the USD leg is not traded, so net
   exposure to the dollar is left open. Hold until the next month-end, then
   re-rank.
6. Positions earn the interest rate differential through the engine's rollover.

Implementation notes
* rebalance = "M": on the forex 24/5 calendar the last session of the month is
  its last weekday. The engine's one forced initial decision (not a month-end)
  applies the same ranking.
* Relative rates come from ctx.carry (r(base) - r(quote), known at the
  decision date). If any of the nine pairs is missing or not finite, the
  ranking cannot be formed and the strategy holds nothing.
* Ties in the ranking are broken deterministically by currency code
  (alphabetical) within equal rates.
* Six legs of 1/3 give a gross of at most 2.0 (less when USD is in a group,
  since its leg is skipped), so no extra scaling is ever needed.
* Prices are not used; lookback is kept small.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

N_LEGS = 3
LEG_WEIGHT = 1.0 / 3.0

# currency -> (pair, sign): long the currency = sign * weight on pair
PAIRS = {
    "EUR": ("EUR_USD", 1.0),
    "GBP": ("GBP_USD", 1.0),
    "AUD": ("AUD_USD", 1.0),
    "NZD": ("NZD_USD", 1.0),
    "JPY": ("USD_JPY", -1.0),
    "CHF": ("USD_CHF", -1.0),
    "CAD": ("USD_CAD", -1.0),
    "NOK": ("USD_NOK", -1.0),
    "SEK": ("USD_SEK", -1.0),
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

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        rates: dict[str, float] = {"USD": 0.0}
        for ccy, (pair, sign) in PAIRS.items():
            diff = ctx.carry.get(pair)
            if diff is None or not math.isfinite(float(diff)):
                return {}
            rates[ccy] = sign * float(diff)

        ranked = sorted(rates, key=lambda c: (-rates[c], c))
        longs = ranked[:N_LEGS]
        shorts = ranked[-N_LEGS:]

        out = {t: 0.0 for t in self.universe}
        for ccy, side in [(c, 1.0) for c in longs] + [(c, -1.0) for c in shorts]:
            if ccy == "USD":
                continue
            pair, sign = PAIRS[ccy]
            out[pair] = float(side * sign * LEG_WEIGHT)
        return out
