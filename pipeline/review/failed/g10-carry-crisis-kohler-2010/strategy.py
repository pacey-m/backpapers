"""G10 currency carry trade (interest differentials and crisis-time exchange rates).

Paper: Kohler, M. (2010), "Exchange Rates During Financial Crises",
BIS Quarterly Review, March 2010. https://www.bis.org/publ/qtrpdf/r_qt1003f.htm

Rules (meta.json "rules"):
1. Universe: the nine USD pairs listed in instruments, which cover the ten G10
   currencies. Decide at the last session of each month.
2. For each of the ten currencies compute its interest rate versus USD, using
   the engine's annual interest-rate difference for each pair. For pairs quoted
   with USD as base (USD_JPY, USD_CHF, USD_CAD, USD_NOK, USD_SEK), the
   currency's rate differential is the negative of the pair's differential.
   USD has differential 0.
3. Rank the ten currencies (including USD) by interest rate, highest first.
4. Go long the top 3 currencies and short the bottom 3, each with total weight
   0.5 on each leg (1/6 per currency, gross exposure 1.0). Express each
   currency position through its pair against USD: a long in currency X is
   long EUR_USD (for EUR) or short USD_JPY (for JPY). A USD position is the
   implicit remainder, so it needs no trade of its own. If USD is among the
   selected currencies, skip its own trade and just hold the remaining pair
   positions.
5. Hold until the next month-end, then re-rank and rebalance. The strategy is
   always invested.

Implementation notes
* Rates come from ctx.carry (r(base) - r(quote), known on the decision date).
  If any of the nine pairs is missing or non-finite, the ranking is undefined
  and the strategy holds nothing that month.
* Ties in the ranking are broken by currency code (alphabetical), so the result
  is deterministic.
* When USD is in the top or bottom 3, its slot is not traded, so that leg holds
  only two pair positions (gross 5/6).
* The engine's forced first decision is not a month-end; the same ranking is
  applied there.
* Prices are not used; the computation is a constant-time sort of ten numbers.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

N_PER_LEG = 3
CURRENCY_WEIGHT = 0.5 / N_PER_LEG  # 1/6 per currency

# (currency, pair, sign): currency rate vs USD = sign * carry[pair];
# pair weight = sign * currency weight.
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
        carry = ctx.carry
        # (rate, currency, pair, sign); USD has rate 0 and no pair.
        entries = [(0.0, "USD", "", 0.0)]
        for ccy, pair, sign in PAIRS:
            if pair not in carry:
                return {}
            c = float(carry[pair])
            if not math.isfinite(c):
                return {}
            entries.append((sign * c, ccy, pair, sign))

        ranked = sorted(entries, key=lambda e: (-e[0], e[1]))
        out = {pair: 0.0 for pair in self.universe}
        for _, ccy, pair, sign in ranked[:N_PER_LEG]:
            if ccy != "USD":
                out[pair] = float(sign * CURRENCY_WEIGHT)
        for _, ccy, pair, sign in ranked[-N_PER_LEG:]:
            if ccy != "USD":
                out[pair] = float(-sign * CURRENCY_WEIGHT)
        return out
