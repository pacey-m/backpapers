"""Dollar-neutral G10 carry (top 3 minus bottom 3).

Paper: Daniel, K., Hodrick, R. J. and Lu, Z. (2017), "The Carry Trade: Risks
and Drawdowns", Critical Finance Review. doi:10.1561/104.00000051

Rules (meta.json "rules"):
1. Universe: the nine G10 currencies against USD (EUR, GBP, AUD, NZD, JPY, CHF,
   CAD, NOK, SEK). Each currency's interest rate is derived from the engine's
   per-pair annual interest-rate difference on the decision date, with USD as
   the reference at zero: for BASE_USD pairs the currency rate is the pair's
   difference (base minus USD), for USD_QUOTE pairs it is minus the pair's
   difference.
2. At each month-end session, rank the nine currencies by interest rate,
   highest first.
3. Go long the top three currencies and short the bottom three, each at weight
   1/3 versus USD (expressed through the pair as +1/3 or -1/3 on BASE_USD pairs
   and the sign reversed on USD_QUOTE pairs). The middle three get weight 0.
4. Long and short legs each sum to 1 in absolute terms, so gross exposure is
   2.0 and the net currency exposure against USD is zero. USD is not a
   position in this sleeve.
5. Rebalance monthly at the last session of each month; hold until the next
   month-end.

Implementation notes
* Rates come from ``ctx.carry`` = r(base) - r(quote) for each pair.
* Ties in the ranking are broken alphabetically by currency code (sort key:
  rate descending, then code ascending); the bottom three are the last three
  of that ordering.
* If ``ctx.carry`` lacks a pair (or has a non-finite value), the ranking cannot
  be formed and the strategy holds nothing that month.
* The signal uses only ``ctx.carry``; ``prices`` is not read. The engine's
  forced first decision (not a month-end) uses the same rule.
* The work per call is constant (nine currencies), with no loops over the
  price history.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

N_LEG = 3
LEG_WEIGHT = 1.0 / 3.0

# currency code -> (pair, sign): sign +1 when the currency is the base (X_USD),
# -1 when USD is the base (USD_X).
PAIRS = {
    "AUD": ("AUD_USD", 1.0),
    "CAD": ("USD_CAD", -1.0),
    "CHF": ("USD_CHF", -1.0),
    "EUR": ("EUR_USD", 1.0),
    "GBP": ("GBP_USD", 1.0),
    "JPY": ("USD_JPY", -1.0),
    "NOK": ("USD_NOK", -1.0),
    "NZD": ("NZD_USD", 1.0),
    "SEK": ("USD_SEK", -1.0),
}


def _rank_key(item: tuple[str, float]) -> tuple[float, str]:
    return (-item[1], item[0])


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
        "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
    ]
    rebalance = "M"
    lookback = 21

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        carry = ctx.carry
        rates: list[tuple[str, float]] = []
        for ccy, (pair, sign) in PAIRS.items():
            if pair not in carry:
                return {}
            diff = float(carry[pair])
            if not math.isfinite(diff):
                return {}
            rates.append((ccy, sign * diff))

        ranked = [ccy for ccy, _ in sorted(rates, key=_rank_key)]
        out = {pair: 0.0 for pair in self.universe}
        for ccy in ranked[:N_LEG]:
            pair, sign = PAIRS[ccy]
            out[pair] = float(sign * LEG_WEIGHT)
        for ccy in ranked[-N_LEG:]:
            pair, sign = PAIRS[ccy]
            out[pair] = float(-sign * LEG_WEIGHT)
        return out
