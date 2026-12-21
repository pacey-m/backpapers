"""G10 FX carry: long the top 3, short the bottom 3 currencies against USD.

Paper: Bartram, S. M., Lohre, H., Pope, P. F. and Ranganathan, A. (2021),
"Navigating the Factor Zoo Around the World: An Institutional Investor
Perspective", Journal of Business Economics 91, 655-703.
doi:10.1007/s11573-021-01035-y

Rules (meta.json "rules"):
1. Universe: the nine pairs EUR_USD, GBP_USD, AUD_USD, NZD_USD, USD_JPY,
   USD_CHF, USD_CAD, USD_NOK, USD_SEK. Each pair stands for one non-USD
   currency (EUR, GBP, AUD, NZD, JPY, CHF, CAD, NOK, SEK) against USD.
2. On the last session of each month, read each pair's annual interest-rate
   difference (base minus quote). For pairs with USD as quote (EUR_USD,
   GBP_USD, AUD_USD, NZD_USD), the currency's carry is the difference itself.
   For pairs with USD as base (USD_JPY, USD_CHF, USD_CAD, USD_NOK, USD_SEK),
   the currency's carry is minus the difference. Either way, carry =
   currency's rate minus USD rate.
3. Rank the nine currencies by carry. Go long the three currencies with the
   highest carry and short the three with the lowest, three currencies in
   each leg. Three middle currencies get weight 0.
4. Weights: each long or short currency position has absolute weight 0.3,
   for gross exposure 1.8 and net exposure 0. To go long a currency with USD
   as quote, take a +0.3 weight on the pair. To go short it, take -0.3. To go
   long a currency in a USD_xxx pair, take -0.3 on the pair. To go short it,
   take +0.3.
5. Hold until the next month-end rebalance and then recompute the ranking.
   No stops and no volatility scaling.

Implementation notes
* Carry comes from ctx.carry[pair] = r(base) - r(quote), known on the
  decision date. Prices are not used for the signal.
* If any of the nine pairs lacks a finite carry value on a decision date, the
  strategy returns None: the previous weights are kept (flat if nothing is
  held yet), as specified in the extraction notes.
* Ties are broken by ticker (alphabetical order): the ranking sorts by carry
  descending, then by pair ticker ascending; the first three are long and the
  last three short.
* The engine's forced first decision is not a month-end; the same ranking is
  applied there so the portfolio is invested when reporting starts.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

# +1 when USD is the quote (a long currency is a long pair), -1 when USD is the base.
PAIR_SIGN = {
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
N_LEG = 3
LEG_WEIGHT = 0.3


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
    lookback = 21

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        rates = ctx.carry
        carry: dict[str, float] = {}
        for pair, sign in PAIR_SIGN.items():
            if pair not in rates:
                return None  # incomplete rates: keep previous weights
            diff = float(rates[pair])
            if not math.isfinite(diff):
                return None
            carry[pair] = sign * diff  # currency's rate minus USD rate

        ranked = sorted(carry, key=lambda p: (-carry[p], p))
        longs = set(ranked[:N_LEG])
        shorts = set(ranked[-N_LEG:])

        out: dict[str, float] = {}
        for pair, sign in PAIR_SIGN.items():
            if pair in longs:
                out[pair] = sign * LEG_WEIGHT
            elif pair in shorts:
                out[pair] = -sign * LEG_WEIGHT
            else:
                out[pair] = 0.0
        return out
