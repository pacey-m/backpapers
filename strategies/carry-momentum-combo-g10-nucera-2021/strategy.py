"""G10 currency carry: high-minus-low interest rate sort.

Paper: Nucera, F., Sarno, L. and Zinna, G. (2024), "Currency Risk Premia Redux",
Review of Financial Studies. doi:10.1093/rfs/hhad049

Rules (meta.json "rules"):
1. Universe: the nine non-US G10 currencies (EUR, JPY, GBP, CHF, CAD, AUD, NZD,
   NOK, SEK), each measured against the US dollar. A positive position in a
   currency means long that currency and short dollars; for pairs quoted as
   USD_XXX this is a short position in the pair.
2. At the last session of each month, the signal for each currency is its annual
   interest rate minus the US dollar interest rate on that date (the counterpart
   of the paper's one-month forward premium).
3. Rank the nine currencies by this signal. The high portfolio is the two
   currencies with the largest rate differential and the low portfolio is the two
   with the smallest (our choice: two per side, the closest match to the paper's
   five groups with nine currencies).
4. Hold the high-minus-low spread: +50% of NAV in each of the two high-rate
   currencies and -50% in each of the two low-rate currencies, and zero in the
   other five. Each leg is 100% of NAV, gross exposure is 200% and there is no
   net dollar position.
5. Hold these weights until the next month-end, then rank again and reset them.
   There is no trend filter, volatility scaling or stop.

Implementation notes
* The signal is ctx.carry, which is r(base) - r(quote). It is used as is for
  X_USD pairs and negated for USD_X pairs, giving r(X) - r(USD). The same sign
  turns a position in currency X into a position in the pair.
* Ties are broken by currency code in alphabetical order. The high side is picked
  first and the low side from the remaining currencies, so they never overlap.
* A currency without a rate is left out of the ranking. If fewer than five
  currencies have a rate, nothing is held.
* The engine's forced initial decision is not a month-end; the same ranking is
  applied to the rates known on that date.
* No price history is used, so lookback is 1.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

# currency code: (pair, sign of the pair position that is long the currency)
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
PER_SIDE = 2
MIN_CURRENCIES = 5
WEIGHT = 0.50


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
        signal: dict[str, float] = {}
        for code, (pair, sign) in CURRENCIES.items():
            carry = ctx.carry.get(pair)
            if carry is not None and math.isfinite(carry):
                signal[code] = sign * float(carry)

        if len(signal) < MIN_CURRENCIES:
            return {}

        high = sorted(signal, key=lambda code: (-signal[code], code))[:PER_SIDE]
        rest = [code for code in signal if code not in high]
        low = sorted(rest, key=lambda code: (signal[code], code))[:PER_SIDE]

        target: dict[str, float] = {}
        for codes, side in ((high, 1.0), (low, -1.0)):
            for code in codes:
                pair, sign = CURRENCIES[code]
                target[pair] = side * sign * WEIGHT
        return target
