"""Good carry: G10 currency carry without AUD, NOK and JPY.

Paper: Bekaert, G. and Panayotov, G. (2020), "Good Carry, Bad Carry", Journal of
Financial and Quantitative Analysis 55(4), 1063-1094.
doi:10.1017/s0022109019000887

Rules (meta.json "rules"):
1. The currency set is fixed: NZD, GBP, SEK, CAD, USD, EUR and CHF. AUD, NOK
   and JPY are never held.
2. On the last session of each month, measure each currency's interest-rate
   difference against the US dollar (its rate minus the US rate; the dollar
   itself is zero), and rank the seven currencies by it.
3. Drop the currency with the median (fourth-ranked) difference. Go long the
   three highest-ranked and short the three lowest-ranked currencies, each with
   an absolute weight of 1/6. Only the rank sets the direction, not the sign of
   the difference. Ties are ordered alphabetically by currency code (our choice).
4. The dollar is ranked and can be one of the long or short legs, but needs no
   trade. Each other selected currency is traded against the dollar: a long
   currency means a positive weight in NZD_USD, GBP_USD or EUR_USD, or a
   negative weight in USD_SEK, USD_CAD or USD_CHF, and a short currency the
   opposite. The dropped currency has weight zero. Gross pair exposure is
   therefore 1 when the dollar is the median currency and 5/6 otherwise.
5. Hold the positions for one month and rebalance to equal weights at the next
   month-end. There are no filters, stops or volatility scaling.

Implementation notes
* ctx.carry[pair] is r(base) - r(quote). For XXX_USD it is already the
  currency's rate minus the US rate; for USD_XXX the sign is flipped.
* If any of the six rate differences is missing or not finite, the ranking
  cannot be formed and the positions are left unchanged (return None).
* The engine's one forced initial decision, before the start of reporting, may
  not be a month-end. It is treated like a month-end, using the rates known on
  that date.
* The signal uses only ctx.carry, so a short price window is enough.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

# Currency -> (pair against the dollar, +1 if the currency is the base, -1 if the quote).
PAIRS = {
    "NZD": ("NZD_USD", 1.0),
    "GBP": ("GBP_USD", 1.0),
    "SEK": ("USD_SEK", -1.0),
    "CAD": ("USD_CAD", -1.0),
    "EUR": ("EUR_USD", 1.0),
    "CHF": ("USD_CHF", -1.0),
}
HOME = "USD"
LEGS = 3
LEG_WEIGHT = 1.0 / 6.0


class Strategy(BaseStrategy):
    universe = ["NZD_USD", "GBP_USD", "USD_SEK", "USD_CAD", "EUR_USD", "USD_CHF"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        diffs = {HOME: 0.0}
        for currency, (pair, sign) in PAIRS.items():
            carry = ctx.carry.get(pair)
            if carry is None or not math.isfinite(carry):
                return None
            diffs[currency] = sign * float(carry)

        # Highest difference first; ties in alphabetical order of currency code.
        ranked = sorted(diffs, key=lambda code: (-diffs[code], code))
        longs = ranked[:LEGS]
        shorts = ranked[-LEGS:]

        target = {pair: 0.0 for pair in self.universe}
        for currency, (pair, sign) in PAIRS.items():
            if currency in longs:
                target[pair] = sign * LEG_WEIGHT
            elif currency in shorts:
                target[pair] = -sign * LEG_WEIGHT
        return target
