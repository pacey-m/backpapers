"""G10 FX carry: long high-rate, short low-rate currencies.

Paper: Gyntelberg, J. and Schrimpf, A. (2011), "FX strategies in periods of
distress", BIS Quarterly Review, December 2011, 29-39.
https://econpapers.repec.org/article/bisbisqtr/1112e.htm

Rules (meta.json "rules"):
1. Universe: nine currencies, each measured against the US dollar: EUR, GBP,
   AUD, NZD (pairs EUR_USD, GBP_USD, AUD_USD, NZD_USD) and JPY, CHF, CAD, NOK,
   SEK (pairs USD_JPY, USD_CHF, USD_CAD, USD_NOK, USD_SEK). The US dollar is the
   reference currency and is not ranked.
2. On the last session of each month, compute each currency's signal as its
   annual interest rate minus the US dollar rate, as known on that date. For the
   XXX_USD pairs this is the pair's rate difference in favour of XXX; for the
   USD_XXX pairs it is that difference in favour of XXX, i.e. the sign of the
   USD-minus-XXX difference reversed. A currency without a value on that date is
   left out of that month's ranking (our choice).
3. Rank the currencies on the signal. Go long the quarter with the highest
   values and short the quarter with the lowest values. A quarter of nine is
   2.25, rounded to 2 currencies on each side (our choice). Ties are broken by
   alphabetical order of the currency code (our choice).
4. Weight equally within each side, with each side worth 100% of NAV (our choice
   of size): each long currency is +50% and each short currency is -50% of NAV,
   for 200% gross exposure. Being long a currency means a positive weight on
   XXX_USD or a negative weight on USD_XXX; being short it is the reverse. The
   other five pairs have zero weight.
5. Rebalance monthly: re-rank at every month-end and reset the four positions to
   their equal weights. Hold them until the next rebalance, with no filter, stop
   or volatility scaling.

Implementation notes
* ctx.carry[pair] is r(base) - r(quote), so the signal is the carry itself for
  XXX_USD pairs and its negative for USD_XXX pairs. The same sign turns a
  currency position back into a pair weight.
* The number per side is round(0.25 * currencies with a signal): 2 with all nine.
  Each side is split equally over that number, so it stays at 100% of NAV if
  some currencies are missing.
* If fewer than four currencies have a signal, nothing is held.
* Ties: both sides pick in alphabetical order among equal signals. Longs are
  picked first and shorts from the remaining currencies, so the two sides never
  overlap.
* The engine's forced initial decision, which is not a month-end, ranks on the
  rates known on that date.
* Only the rates are used, not past prices, so lookback is 1.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

# currency: (pair, sign). sign is +1 if the currency is the base of the pair, -1 if it is the quote.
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
FRACTION = 0.25
MIN_CURRENCIES = 4
SIDE_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
        "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
    ]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {pair: 0.0 for pair in self.universe}

        signals: dict[str, float] = {}
        for currency, (pair, sign) in CURRENCIES.items():
            carry = ctx.carry.get(pair)
            if carry is not None and math.isfinite(carry):
                signals[currency] = sign * float(carry)
        if len(signals) < MIN_CURRENCIES:
            return target

        per_side = round(FRACTION * len(signals))
        longs = sorted(signals, key=lambda c: (-signals[c], c))[:per_side]
        rest = [c for c in signals if c not in longs]
        shorts = sorted(rest, key=lambda c: (signals[c], c))[:per_side]

        size = SIDE_WEIGHT / per_side
        for side, direction in ((longs, 1.0), (shorts, -1.0)):
            for currency in side:
                pair, sign = CURRENCIES[currency]
                target[pair] = direction * sign * size
        return target
