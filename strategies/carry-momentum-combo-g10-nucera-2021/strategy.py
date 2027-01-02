"""Currency carry high-minus-low portfolio (G10).

Paper: Nucera, F., Sarno, L. and Zinna, G. (2024), "Currency Risk Premia Redux",
Review of Financial Studies. doi:10.1093/rfs/hhad049

Rules (meta.json "rules"):
1. Universe: the nine non-dollar G10 currencies (EUR, GBP, AUD, NZD, JPY, CHF,
   CAD, NOK, SEK), each measured and traded against the US dollar. The dollar
   itself is not ranked.
2. At the last session of each month, compute each currency's forward discount
   as its interest rate minus the US interest rate on that date (the pair's rate
   difference as it stands for EUR_USD, GBP_USD, AUD_USD and NZD_USD, with the
   sign reversed for the USD_ pairs).
3. Rank the currencies by this value. The paper forms five portfolios; with nine
   currencies, the low portfolio is the two with the lowest values and the high
   portfolio the two with the highest (our choice of two per group). Ties are
   broken by alphabetical order of the currency code (our choice), and a currency
   without a price or rate on the date is left out of the ranking (our choice).
4. Go long each of the two high-rate currencies at 50% of NAV and short each of
   the two low-rate currencies at 50% of NAV, equal-weighted within each side, so
   each side totals 100% and gross exposure is 200%. The other currencies get
   zero. For USD_ pairs, being long the foreign currency is a negative weight on
   the pair and being short it is a positive weight.
5. Hold until the next month-end, then rank again and reset the weights to their
   targets. There is no filter, stop or volatility scaling.

Implementation notes
* ctx.carry[pair] is r(base) - r(quote), so foreign minus US is +carry for X_USD
  and -carry for USD_X. The same sign turns a currency position into a pair weight.
* Ties: one ascending ranking by (value, currency code). The first two are the low
  group and the last two the high group, so in a tie at the top the
  alphabetically later code is ranked higher.
* If fewer than four currencies can be ranked, the two groups cannot be filled
  without overlapping, so nothing is held.
* No history is needed, so lookback is 1: only the decision date's price is used.
* The engine's one forced initial decision, which is usually not a month-end,
  ranks on that date's rates.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

# currency code: (pair, +1 if the currency is the base, -1 if it is the quote)
CURRENCIES = {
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
GROUP_SIZE = 2
POSITION = 0.5


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD", "USD_JPY",
                "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        ranked: list[tuple[float, str, str, float]] = []
        for code, (pair, sign) in CURRENCIES.items():
            rate_diff = ctx.carry.get(pair)
            if rate_diff is None or not math.isfinite(rate_diff) or not math.isfinite(close[pair]):
                continue
            ranked.append((sign * float(rate_diff), code, pair, sign))

        if len(ranked) < 2 * GROUP_SIZE:
            return {}
        ranked.sort()

        target = {pair: 0.0 for pair in self.universe}
        for _, _, pair, sign in ranked[:GROUP_SIZE]:
            target[pair] = -sign * POSITION
        for _, _, pair, sign in ranked[-GROUP_SIZE:]:
            target[pair] = sign * POSITION
        return target
