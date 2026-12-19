"""G10 currency carry trade (hot-money proxy).

Paper: Gaulard, M. (2012), "The 'hot money' phenomenon in Brazil", Brazilian
Journal of Political Economy. doi:10.1590/s0101-31572012000300002

Rules (meta.json "rules"):
1. At each month-end, read each pair's annual interest-rate difference. Convert
   it to a per-currency rate relative to USD. USD has a rate of 0. For a pair
   BASE_USD, the currency rate is the pair's differential. For a pair USD_QUOTE,
   the currency rate is minus the pair's differential.
2. Rank the 10 currencies (including USD) by this relative rate.
3. Go long each of the 3 highest-rate currencies and short each of the 3
   lowest-rate currencies, with 0.25 NAV notional per currency (gross
   exposure 1.5).
4. Express each currency position through its USD pair. A long currency means
   long BASE_USD or short USD_QUOTE. A short currency means the opposite. USD
   itself needs no trade. Its position is the implicit offset, so pair weights
   are the currency weights with the sign adjusted for pair orientation.
5. Hold until the next month-end, then re-rank and rebalance. Rollover interest
   is earned by the engine.

Implementation notes
* Rates come from ``ctx.carry[pair]`` = r(base) - r(quote), known on the
  decision date. Prices are not used by the signal.
* When USD itself ranks among the top 3 or bottom 3, its 0.25 slot needs no
  trade (rule 4), so the pair gross exposure is then 1.25 instead of 1.5.
* Ties in the rate are broken deterministically by currency code (alphabetical).
* If ``ctx.carry`` lacks any of the nine pairs (or a value is not finite), the
  strategy holds nothing.
* The engine's forced first decision is not a month-end; it is ranked the same way.
* The work per call is a handful of dictionary lookups and one sort of ten
  items; ``lookback`` is kept short because the signal uses no prices.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

N_SIDE = 3
WEIGHT_PER_CURRENCY = 0.25

# (currency, USD pair, sign of the pair weight for a long currency position)
PAIRS: list[tuple[str, str, float]] = [
    ("EUR", "EUR_USD", 1.0),
    ("GBP", "GBP_USD", 1.0),
    ("AUD", "AUD_USD", 1.0),
    ("NZD", "NZD_USD", 1.0),
    ("JPY", "USD_JPY", -1.0),
    ("CHF", "USD_CHF", -1.0),
    ("CAD", "USD_CAD", -1.0),
    ("NOK", "USD_NOK", -1.0),
    ("SEK", "USD_SEK", -1.0),
]


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
        "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
    ]
    rebalance = "M"
    lookback = 20

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        carry = ctx.carry
        # (rate, currency, pair, orientation sign); USD has rate 0 and no pair.
        rows: list[tuple[float, str, str, float]] = [(0.0, "USD", "", 0.0)]
        for ccy, pair, sign in PAIRS:
            if pair not in carry:
                return {}
            diff = float(carry[pair])
            if not math.isfinite(diff):
                return {}
            rows.append((sign * diff, ccy, pair, sign))

        # Descending by rate, ties by currency code.
        desc = sorted(rows, key=_desc_key)
        # Ascending by rate, ties by currency code.
        asc = sorted(rows, key=_asc_key)

        out: dict[str, float] = {t: 0.0 for t in self.universe}
        for _, ccy, pair, sign in desc[:N_SIDE]:
            if ccy != "USD":
                out[pair] = float(sign * WEIGHT_PER_CURRENCY)
        for _, ccy, pair, sign in asc[:N_SIDE]:
            if ccy != "USD":
                out[pair] = float(-sign * WEIGHT_PER_CURRENCY)
        return out


def _desc_key(row: tuple[float, str, str, float]) -> tuple[float, str]:
    return (-row[0], row[1])


def _asc_key(row: tuple[float, str, str, float]) -> tuple[float, str]:
    return (row[0], row[1])
