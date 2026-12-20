"""G10 currency carry trade (funding vs investment currencies).

Paper: Mikhailov, A. Yu. (2018), "The Yield of the Carry Trade Strategy",
Finance: Theory and Practice 22(3), 52-63. doi:10.26794/2587-5671-2018-22-3-52-63

Rules (meta.json "rules"):
1. At each month-end, read the annual interest-rate difference of each of the
   9 USD pairs, and derive each currency's rate relative to USD (the USD itself
   is 0).
2. Rank the 10 G10 currencies (including USD) by their interest rate.
3. Go long the 3 highest-rate currencies and short the 3 lowest-rate
   currencies, each leg with equal weights, expressed through the USD pairs
   (a long currency = long that currency against USD, with the sign flipped for
   pairs quoted USD_XXX; USD itself as a leg is the absence of a position in
   its own pair).
4. Scale weights so that the long side sums to 0.5 and the short side to -0.5
   of NAV in absolute terms (gross exposure 1).
5. Hold until the next month-end rebalance.

Implementation notes
* A currency's rate relative to USD is ctx.carry["X_USD"] for pairs quoted
  X_USD and -ctx.carry["USD_X"] for pairs quoted USD_X; USD is 0.
* Each selected currency gets +/- 0.5/3. If USD is among the top or bottom 3,
  its slice has no pair and is simply dropped (that leg then sums to less than
  0.5 in absolute terms; the net USD exposure is left as it is).
* Ties in the ranking are broken alphabetically by currency code, so the
  result is deterministic.
* If ctx.carry lacks any of the 9 pairs (or has a non-finite value), the
  strategy holds nothing that month.
* The engine's forced first decision is not a month-end; the same rule is
  applied with the carry known on that date.
* Prices are not used by the signal; lookback is a short, ordinary window so
  the engine's warm-up and data loading stay simple.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

N_LEG = 3
LEG_GROSS = 0.5
# currency -> (pair, sign of pair weight for a long position in the currency)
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
        "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
        "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
    ]
    rebalance = "M"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        carry = dict(ctx.carry) if ctx.carry is not None else {}

        rates: list[tuple[float, str]] = [(0.0, "USD")]
        for ccy, (pair, sign) in PAIRS.items():
            if pair not in carry or carry[pair] is None:
                return flat
            value = float(carry[pair])
            if not math.isfinite(value):
                return flat
            rates.append((sign * value, ccy))

        longs = [c for _, c in sorted(rates, key=lambda x: (-x[0], x[1]))[:N_LEG]]
        shorts = [c for _, c in sorted(rates, key=lambda x: (x[0], x[1]))[:N_LEG]]

        slice_w = LEG_GROSS / N_LEG
        out = dict(flat)
        for ccy in longs:
            if ccy in PAIRS:
                pair, sign = PAIRS[ccy]
                out[pair] = float(sign * slice_w)
        for ccy in shorts:
            if ccy in PAIRS:
                pair, sign = PAIRS[ccy]
                out[pair] = float(-sign * slice_w)
        return out
