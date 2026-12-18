"""G10 currency carry trade (peso problem paper).

Paper: Burnside, C., Eichenbaum, M., Kleshchelski, I. and Rebelo, S. (2010),
"Do Peso Problems Explain the Returns to the Carry Trade?", Review of
Financial Studies. doi:10.1093/rfs/hhq138

Rules (meta.json "rules"):
1. Universe: the nine USD pairs listed, plus USD itself as the tenth currency.
2. At each month-end, for each currency compute its interest rate versus USD
   from the pair's annual interest-rate difference, signed so that a higher
   value means the currency has the higher rate (for pairs quoted USD_XXX the
   currency's rate difference is the negative of the pair's base-minus-quote
   difference).
3. USD has a rate difference of 0 versus itself. Rank all ten currencies by
   interest rate.
4. Go long the 3 highest-rate currencies and short the 3 lowest-rate
   currencies, each at weight 1/3 of the long leg and short leg respectively
   (long gross 1.0, short gross 1.0, total gross 2.0).
5. Express each non-USD currency position through its USD pair (long currency
   = long EUR_USD, or short USD_JPY etc.). If USD is in the long or short
   group, its weight is implemented by the offsetting net USD position (i.e.
   no separate trade); the rest is left unhedged.
6. Hold until the next month-end rebalance, then recompute and rebalance to
   the new equal weights.

Implementation notes
* A currency's rate versus USD is ctx.carry["X_USD"] for pairs with USD as the
  quote, and -ctx.carry["USD_X"] for pairs with USD as the base.
* All ten currencies are sorted once by (rate descending, currency code); the
  first three form the long group and the last three the short group, so ties
  are broken deterministically and the groups never overlap.
* If USD falls in a group, it gets no trade; the other currencies of that
  group keep 1/3 each (so that leg's gross is 2/3).
* Each non-USD currency maps to exactly one pair, so netting per pair is
  trivial: long X = +1/3 on X_USD or -1/3 on USD_X; short X is the opposite.
* If ctx.carry lacks any required pair (or it is not finite), the strategy
  holds nothing, since the ranking cannot be computed.
* Prices are not used by the signal; the work per call is a handful of
  dictionary lookups and a sort of ten items, with no loops over history.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

N_LEG = 3
LEG_WEIGHT = 1.0 / 3.0

# (currency, pair, sign): sign +1 if the currency is the pair's base, -1 if quote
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
    lookback = 22

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        carry = ctx.carry
        # (negative rate, currency code, pair, sign) for a deterministic sort
        rows: list[tuple[float, str, str, float]] = [(0.0, "USD", "", 0.0)]
        for ccy, pair, sign in PAIRS:
            if pair not in carry:
                return {}
            value = float(carry[pair])
            if not math.isfinite(value):
                return {}
            rows.append((-sign * value, ccy, pair, sign))

        rows.sort(key=lambda r: (r[0], r[1]))
        longs = rows[:N_LEG]
        shorts = rows[-N_LEG:]

        out: dict[str, float] = {}
        for _, ccy, pair, sign in longs:
            if ccy != "USD":
                out[pair] = float(sign * LEG_WEIGHT)
        for _, ccy, pair, sign in shorts:
            if ccy != "USD":
                out[pair] = float(-sign * LEG_WEIGHT)
        return out
