"""Interwar currency momentum: two recent winners minus two recent losers.

Paper: Accominotti, O. and Chambers, D. (2016), "If You're So Smart: John
Maynard Keynes and Currency Speculation in the Interwar Years", The Journal of
Economic History 76(2), 342-386. doi:10.1017/s0022050716000589

Rules (meta.json "rules"):
1. Universe: the ten G10 currencies (USD, EUR, JPY, GBP, CHF, CAD, AUD, NZD,
   NOK, SEK). All ten are ranked, including the US dollar, which serves as the
   numeraire.
2. At the last session of each month, compute each currency's one-month spot
   appreciation as the log change in its US dollar value between the previous
   month-end close and the current one. For EUR, GBP, AUD and NZD this is
   ln(P_t / P_prev) of the XXX_USD pair. For JPY, CHF, CAD, NOK and SEK it is
   -ln(P_t / P_prev) of the USD_XXX pair. For USD it is zero. Interest rates do
   not enter the signal.
3. Rank the ten currencies on this figure. The High portfolio is the two with
   the largest appreciation and the Low portfolio is the two with the smallest
   (largest depreciation).
4. Weight the currencies equally within each portfolio: +50% of NAV in each High
   currency and -50% in each Low currency, so the strategy is High minus Low. A
   currency weight w becomes a pair weight of w on XXX_USD, or -w on USD_XXX. A
   US dollar selection needs no position of its own. All other pairs have zero
   weight.
5. Rebalance every month to the new ranking and hold the positions until the
   next month-end.

Implementation notes
* A month-end close is the last close of each calendar month in the window. The
  decision date's close is the last row, so it is the "current" month-end. (The
  engine's one forced initial decision, before the out-of-sample start, is not a
  month-end; there the latest close stands in for it.)
* All weights are zero until two month-end closes are available.
* Exact ties are broken by currency code in alphabetical order (stable sort).
* When the US dollar is in High or Low, its 50% is not redistributed, so gross
  pair exposure is then 1.5 instead of 2.
* lookback = 45 weekdays always reaches back to the previous month-end.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

# currency -> (pair, sign): sign is +1 for XXX_USD and -1 for USD_XXX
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
NUMERAIRE = "USD"
PORTFOLIO_SIZE = 2
CURRENCY_WEIGHT = 0.50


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
    lookback = 45

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {pair: 0.0 for pair in self.universe}
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < 2:
            return target

        previous = month_end.iloc[-2]
        current = month_end.iloc[-1]
        appreciation = {NUMERAIRE: 0.0}
        for currency, (pair, sign) in PAIRS.items():
            change = sign * math.log(float(current[pair]) / float(previous[pair]))
            if not math.isfinite(change):
                return target
            appreciation[currency] = change

        # Alphabetical first, then a stable sort, so that ties are deterministic.
        ranked = pd.Series(appreciation).sort_index().sort_values(ascending=False, kind="stable")
        high = ranked.index[:PORTFOLIO_SIZE]
        low = ranked.index[-PORTFOLIO_SIZE:]

        for currencies, currency_weight in ((high, CURRENCY_WEIGHT), (low, -CURRENCY_WEIGHT)):
            for currency in currencies:
                if currency == NUMERAIRE:
                    continue
                pair, sign = PAIRS[currency]
                target[pair] = sign * currency_weight
        return target
