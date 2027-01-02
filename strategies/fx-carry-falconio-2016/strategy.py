"""High-minus-low currency carry trade (unconditional, G10 against the US dollar).

Paper: Falconio, A. (2016), "Carry Trades and Monetary Conditions", ECB Working
Paper Series No. 1968. doi:10.2139/ssrn.2854134

Rules (meta.json "rules"):
1. The investable set is the nine non-dollar G10 currencies (EUR, GBP, AUD, NZD,
   JPY, CHF, CAD, NOK, SEK), each against the US dollar. Being long a currency
   means long the pair when it is the base (EUR_USD, GBP_USD, AUD_USD, NZD_USD)
   and short the pair when the dollar is the base (USD_JPY, USD_CHF, USD_CAD,
   USD_NOK, USD_SEK).
2. On the last session of each month, measure each currency's forward discount as
   its short-term interest rate minus the US dollar rate, taken from the pair's
   annual interest-rate difference on that date (sign flipped for pairs quoted
   with USD as the base).
3. Rank the currencies from the lowest to the highest difference. The low
   portfolio holds the two lowest and the high portfolio holds the two highest.
4. Go long the high portfolio and short the low portfolio, with equal weights
   inside each: +50% of NAV in each of the two highest-rate currencies and -50% in
   each of the two lowest-rate currencies. The other five currencies get zero
   weight.
5. Hold for one month and rank again at the next month-end. The position is always
   on: there is no monetary policy condition, volatility scaling, stop or other
   filter.

Implementation notes
* ctx.carry[pair] is r(base) - r(quote), so a currency's rate minus the dollar rate
  is carry for XXX_USD and -carry for USD_XXX.
* Equal differences are ordered by currency code (alphabetically, ascending), so
  among tied currencies the earlier code ranks lower.
* A currency with no price or rate on the decision date is left out of the ranking.
  Each side still holds two currencies. With fewer than four currencies available
  nothing is held.
* A full set of target weights is returned at every decision, so positions are
  reset to +/-50% each month even if the membership is unchanged. Gross exposure
  is exactly 2.0.
* The engine's one forced initial decision is not a month-end; the ranking uses the
  rates known on that date.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

# currency code -> (pair, sign of the pair weight that is long the currency)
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
PER_SIDE = 2
LEG_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
        "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
    ]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        ranked: list[tuple[float, str]] = []
        for code, (pair, sign) in CURRENCIES.items():
            carry = ctx.carry.get(pair)
            if carry is None or not math.isfinite(carry) or not math.isfinite(close[pair]):
                continue
            ranked.append((sign * float(carry), code))

        target = {pair: 0.0 for pair in self.universe}
        if len(ranked) < 2 * PER_SIDE:
            return target

        ranked.sort()
        for _, code in ranked[:PER_SIDE]:
            pair, sign = CURRENCIES[code]
            target[pair] = -LEG_WEIGHT * sign
        for _, code in ranked[-PER_SIDE:]:
            pair, sign = CURRENCIES[code]
            target[pair] = LEG_WEIGHT * sign
        return target
