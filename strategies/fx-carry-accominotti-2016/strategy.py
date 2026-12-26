"""Interwar currency carry trade, tested on G10 currencies.

Paper: Accominotti, O. and Chambers, D. (2016), "If You're So Smart: John
Maynard Keynes and Currency Speculation in the Interwar Years", The Journal of
Economic History 76(2). doi:10.1017/s0022050716000589

Rules (meta.json "rules"):
1. The currencies are USD, EUR, GBP, AUD, NZD, JPY, CHF, CAD, NOK and SEK, each
   foreign currency traded through its pair against the US dollar.
2. Decide on the last session of each month.
3. For each non-dollar currency, take its annual interest rate minus the US
   dollar rate as known on the decision date: this is the pair's interest-rate
   difference for EUR_USD, GBP_USD, AUD_USD and NZD_USD, and the negative of the
   pair's difference for USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK. The US
   dollar's value is zero.
4. Rank all ten currencies by this value from highest to lowest. Break exact
   ties by the order in which the currencies are listed in the first rule.
5. Give each of the top three currencies a position of +1/3 of NAV and each of
   the bottom three a position of -1/3 of NAV; the middle four get zero.
6. Turn currency positions into pair weights: for a currency that is the base of
   its pair (EUR, GBP, AUD, NZD) the pair weight equals the currency position;
   for a currency that is the quote (JPY, CHF, CAD, NOK, SEK) the pair weight is
   the currency position with the sign reversed.
7. If the US dollar falls in the top or bottom three, it needs no trade of its
   own: its exposure arises from the other currencies' dollar pairs. The sum of
   absolute pair weights is therefore at most 2.
8. If a currency lacks a price or interest rate on the decision date, leave it
   out of the ranking. If fewer than six currencies remain, hold no positions.
9. Hold the weights until the next month-end decision.

Implementation notes
* ctx.carry[pair] is r(base) - r(quote), so it is used as is for X_USD pairs and
  negated for USD_X pairs.
* The US dollar is always in the ranking (value zero) and counts towards the six
  currencies required by rule 8.
* The engine's one forced initial decision is not a month-end; the same rules
  are applied there using the data known on that date.
* Only the decision date's price is needed, so lookback = 1.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

# Listed in the order of rule 1, which also breaks ties.
CURRENCIES = ["USD", "EUR", "GBP", "AUD", "NZD", "JPY", "CHF", "CAD", "NOK", "SEK"]

# currency -> (pair, sign): +1 if the currency is the base of its pair, -1 if it
# is the quote. The sign converts both the carry and the position.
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

N_SIDE = 3
POSITION = 1.0 / 3.0
MIN_CURRENCIES = 6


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
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        last = prices.iloc[-1]

        # Interest rate of each available currency minus the US dollar rate.
        values: dict[str, float] = {}
        for currency in CURRENCIES:
            if currency == "USD":
                values[currency] = 0.0
                continue
            pair, sign = PAIRS[currency]
            if pair not in last.index or pair not in ctx.carry:
                continue
            price = float(last[pair])
            carry = float(ctx.carry[pair])
            if math.isfinite(price) and math.isfinite(carry):
                values[currency] = sign * carry

        target = {pair: 0.0 for pair in self.universe}
        if len(values) < MIN_CURRENCIES:
            return target

        # sorted() is stable, so exact ties keep the order of CURRENCIES.
        ranked = sorted(values, key=lambda c: -values[c])
        positions = {c: POSITION for c in ranked[:N_SIDE]}
        positions.update({c: -POSITION for c in ranked[-N_SIDE:]})

        for currency, position in positions.items():
            if currency == "USD":
                continue
            pair, sign = PAIRS[currency]
            target[pair] = sign * position
        return target
