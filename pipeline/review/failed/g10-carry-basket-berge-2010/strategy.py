"""G10 currency carry basket (Berge-Jorda-Taylor).

Paper: Berge, T. J., Jorda, O. and Taylor, A. M. (2010), "Currency Carry
Trades", NBER International Seminar on Macroeconomics. doi:10.1086/658309

Rules (meta.json "rules"):
1. On the last session of each month, read each pair's annual interest-rate
   difference and convert it into each currency's rate relative to USD (the
   USD rate is 0 by construction). Pairs with USD as base (USD_JPY, USD_CHF,
   USD_CAD, USD_NOK, USD_SEK) have their sign inverted when expressing the
   foreign currency's rate.
2. Rank the ten G10 currencies (including USD) by interest rate, highest to
   lowest.
3. Go long the top 3 currencies and short the bottom 3, each with weight 1/3
   of the long leg and of the short leg (so each leg has gross 1, total
   gross 2).
4. Express each currency position through its USD pair: a long currency X is
   long X_USD or short USD_X; a short currency is the reverse. A USD position
   is the negative sum of the other positions' exposure, so it is not traded
   separately. Hence if USD is selected, its weight is realised by offsetting
   the other pairs and is not traded on its own.
5. Hold until the next month-end, then re-rank and rebalance. Keep total
   absolute weight at most 2.

Implementation notes
* A currency's rate relative to USD is ctx.carry["X_USD"] or
  -ctx.carry["USD_X"]; USD itself is 0.
* Ties in the ranking are broken deterministically by currency code
  (alphabetical) so the output is reproducible.
* If USD falls in the top or bottom 3, its slot gets no pair trade; the other
  selected currencies keep 1/3 each, so gross is then 5/3 rather than 2.
* If ctx.carry lacks (or has a non-finite value for) any of the nine pairs,
  the strategy holds nothing that month.
* Prices are not needed for the signal (prices is never read); the engine's
  one forced first decision (not a month-end) is treated like a month-end.
* The work per call is constant: one read of each of nine carry values and a
  sort of ten numbers.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

N_LEG = 3
LEG_WEIGHT = 1.0 / 3.0

UNIVERSE = [
    "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
    "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
]

# (currency, pair, sign): pair weight = sign * currency weight;
# currency rate vs USD = sign * carry[pair]
PAIRS = (
    ("EUR", "EUR_USD", 1.0),
    ("GBP", "GBP_USD", 1.0),
    ("AUD", "AUD_USD", 1.0),
    ("NZD", "NZD_USD", 1.0),
    ("JPY", "USD_JPY", -1.0),
    ("CHF", "USD_CHF", -1.0),
    ("CAD", "USD_CAD", -1.0),
    ("NOK", "USD_NOK", -1.0),
    ("SEK", "USD_SEK", -1.0),
)


class Strategy(BaseStrategy):
    universe = list(UNIVERSE)
    rebalance = "M"
    lookback = 22

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in UNIVERSE}
        carry = ctx.carry

        # (negative rate, currency code, pair, sign); USD has no pair
        entries = [(0.0, "USD", "", 0.0)]
        for ccy, pair, sign in PAIRS:
            if pair not in carry:
                return out
            value = float(carry[pair])
            if not math.isfinite(value):
                return out
            entries.append((-sign * value, ccy, pair, sign))

        entries.sort(key=lambda e: (e[0], e[1]))
        longs = entries[:N_LEG]
        shorts = entries[-N_LEG:]

        for _, ccy, pair, sign in longs:
            if ccy != "USD":
                out[pair] = float(sign * LEG_WEIGHT)
        for _, ccy, pair, sign in shorts:
            if ccy != "USD":
                out[pair] = float(-sign * LEG_WEIGHT)
        return out
