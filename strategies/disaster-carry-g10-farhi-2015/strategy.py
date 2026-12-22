"""G10 carry trade as disaster-risk premium.

Paper: Farhi, E. and Gabaix, X. (2015), "Rare Disasters and Exchange Rates",
The Quarterly Journal of Economics. doi:10.1093/qje/qjv040

Rules (meta.json "rules"):
1. Universe: ten currencies, USD plus EUR, GBP, AUD, NZD, JPY, CHF, CAD, NOK,
   SEK, traded through the nine USD pairs listed.
2. On the last weekday of each month, read each pair's annual interest-rate
   difference (base minus quote) from the engine.
3. Convert to a per-currency rate relative to USD. USD gets 0. For pairs where
   the currency is the base (EUR_USD, GBP_USD, AUD_USD, NZD_USD) use the
   difference. For pairs where the currency is the quote (USD_JPY, USD_CHF,
   USD_CAD, USD_NOK, USD_SEK) use minus the difference.
4. Rank the ten currencies by this rate. Go long the top 3 with weight 1/3 each
   and short the bottom 3 with weight -1/3 each.
5. Translate currency weights into pair weights. A base currency takes the same
   sign as its currency weight. A quote currency takes the opposite sign (long
   JPY means short USD_JPY). USD's own weight is implied by the pair positions
   and is not traded.
6. Hold until the next month-end. Gross exposure is at most 2 and no extra
   leverage is used.

Implementation notes
* The signal is ``ctx.carry`` only; prices are not used (lookback is minimal).
* If any of the nine pairs is missing from ``ctx.carry`` (or is not finite),
  the strategy returns None and keeps its previous positions (extraction note).
  At the forced first decision this means staying flat until data is available.
* Ties in the rate are broken by the order USD, EUR, GBP, AUD, NZD, JPY, CHF,
  CAD, NOK, SEK (rule 1's order; USD first, then the instruments list order).
* When USD itself ranks in the top or bottom 3, its 1/3 weight is implied by
  the other pair positions and nothing is traded for it, so gross exposure is
  then 4/3 instead of 2.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

N_SIDE = 3
LEG_WEIGHT = 1.0 / 3.0

# currency -> (pair, sign of currency exposure per unit of pair weight)
BASE_PAIRS = {"EUR": "EUR_USD", "GBP": "GBP_USD", "AUD": "AUD_USD", "NZD": "NZD_USD"}
QUOTE_PAIRS = {
    "JPY": "USD_JPY",
    "CHF": "USD_CHF",
    "CAD": "USD_CAD",
    "NOK": "USD_NOK",
    "SEK": "USD_SEK",
}
CURRENCY_ORDER = ["USD", "EUR", "GBP", "AUD", "NZD", "JPY", "CHF", "CAD", "NOK", "SEK"]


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
        carry = ctx.carry
        for pair in self.universe:
            value = carry.get(pair)
            if value is None or not math.isfinite(float(value)):
                return None  # data missing: keep previous positions

        rates: dict[str, float] = {"USD": 0.0}
        for ccy, pair in BASE_PAIRS.items():
            rates[ccy] = float(carry[pair])
        for ccy, pair in QUOTE_PAIRS.items():
            rates[ccy] = -float(carry[pair])

        ranked = sorted(CURRENCY_ORDER, key=lambda c: (-rates[c], CURRENCY_ORDER.index(c)))
        ccy_weight = {c: 0.0 for c in CURRENCY_ORDER}
        for c in ranked[:N_SIDE]:
            ccy_weight[c] = LEG_WEIGHT
        for c in ranked[-N_SIDE:]:
            ccy_weight[c] = -LEG_WEIGHT

        out: dict[str, float] = {}
        for ccy, pair in BASE_PAIRS.items():
            out[pair] = float(ccy_weight[ccy])
        for ccy, pair in QUOTE_PAIRS.items():
            out[pair] = float(-ccy_weight[ccy])
        return out
