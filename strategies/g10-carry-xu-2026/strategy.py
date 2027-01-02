"""Developed-currency carry long-short (G10).

Paper: Xu, Q. L., Kozhan, R. and Taylor, M. (2026), "Prospect Theory and Currency
Returns: Empirical Evidence", Journal of Financial and Quantitative Analysis.
doi:10.1017/s0022109026103469

Rules (meta.json "rules"):
1. Universe: the foreign currencies AUD, CAD, CHF, EUR, GBP, JPY, NOK, NZD and
   SEK, each measured against the US dollar. The dollar itself is not ranked.
2. Signal: on the last session of each month, take for each currency its annual
   interest rate minus the US dollar rate (the forward discount, or
   interest-rate differential), as known on that date.
3. Rebalance once a month on that signal and hold the positions until the next
   month-end rebalance.
4. Rank the nine currencies by the differential, following the paper's
   five-portfolio sort from low to high. Buy the two with the highest values
   (the high-interest portfolio) and sell short the two with the lowest (the
   low-interest portfolio). Break ties by the alphabetical order of the currency
   code (our choice).
5. Weight the currencies equally within each side (our choice): +50% of NAV in
   each of the two bought and -50% in each of the two sold, so 100% long and
   100% short. The other five currencies get zero weight. For pairs quoted as
   USD_XXX, buying the currency means a negative weight on the pair and selling
   it a positive weight.

Implementation notes
* ctx.carry[pair] is r(base) - r(quote). The currency's rate minus the USD rate
  is therefore ctx.carry for XXX_USD pairs and its negative for USD_XXX pairs.
* Currencies are sorted ascending by (differential, currency code). The first two
  are sold and the last two bought, so among tied currencies the alphabetically
  earlier one ranks lower.
* A currency without a differential is left out of that month's ranking. With
  fewer than four ranked currencies, nothing is held.
* The signal uses no price history, so lookback is only a few sessions.
* The engine's one forced initial decision is not a month-end; it uses the
  differentials known on that date.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

# currency code -> (pair, sign): sign is +1 when the currency is the base of the
# pair (XXX_USD) and -1 when the dollar is the base (USD_XXX).
CURRENCIES: dict[str, tuple[str, float]] = {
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
N_SIDE = 2
SIDE_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = [
        "AUD_USD",
        "EUR_USD",
        "GBP_USD",
        "NZD_USD",
        "USD_CAD",
        "USD_CHF",
        "USD_JPY",
        "USD_NOK",
        "USD_SEK",
    ]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {pair: 0.0 for pair in self.universe}

        ranked: list[tuple[float, str]] = []
        for code, (pair, sign) in CURRENCIES.items():
            carry = ctx.carry.get(pair)
            if carry is not None and math.isfinite(carry):
                ranked.append((sign * float(carry), code))
        if len(ranked) < 2 * N_SIDE:
            return target
        ranked.sort()

        for _, code in ranked[-N_SIDE:]:
            pair, sign = CURRENCIES[code]
            target[pair] = sign * SIDE_WEIGHT
        for _, code in ranked[:N_SIDE]:
            pair, sign = CURRENCIES[code]
            target[pair] = -sign * SIDE_WEIGHT
        return target
