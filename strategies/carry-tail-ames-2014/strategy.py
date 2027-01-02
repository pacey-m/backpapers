"""Currency carry trade: high-minus-low interest rate baskets (G10).

Paper: Ames, M., Peters, G. W., Bagnarosa, G. and Kosmidis, I. (2014), "Upside
and Downside Risk Exposures of Currency Carry Trades via Tail Dependence",
arXiv:1406.4322.

Rules (meta.json "rules"):
1. Universe: the nine non-dollar G10 currencies, each against the US dollar,
   traded as EUR_USD, GBP_USD, AUD_USD, NZD_USD, USD_JPY, USD_CHF, USD_CAD,
   USD_NOK and USD_SEK. The dollar is the base currency of the comparison and is
   not ranked.
2. On every session, measure each foreign currency's annual interest-rate
   difference against the dollar (the foreign rate minus the US rate) as known on
   that date. For the pairs quoted USD_XXX, reverse the sign of the pair's rate
   difference so that it refers to currency XXX.
3. Investment basket: the 2 currencies with the highest rate difference. Two is
   one fifth of the nine currencies rounded to the nearest whole number (our
   choice of rounding).
4. Funding basket: the 2 currencies with the lowest (most negative) rate
   difference, whatever the sign.
5. Go long each investment-basket currency with a weight of 50% of NAV and short
   each funding-basket currency with 50% of NAV (100% long, 100% short). Long a
   currency means a positive weight in XXX_USD or a negative weight in USD_XXX;
   short is the opposite. All other pairs have zero weight.
6. Re-form both baskets daily from that day's rate differences and set the target
   weights again; there is no other filter, stop or volatility scaling.

Implementation notes
* ctx.carry[pair] is r(base) - r(quote), so the foreign-minus-US difference is
  that number for XXX_USD and its negative for USD_XXX.
* A pair with no price or no rate on the date is left out of the ranking. With
  fewer than 4 currencies available, no positions are held.
* Ties in the rate difference are broken by currency code in alphabetical order,
  in both baskets. The investment basket is chosen first and the funding basket
  from the remaining currencies, so the two never overlap.
* No price history is used, so lookback is 1.
* Full target weights are returned on every session.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

BASKET_SIZE = 2
WEIGHT = 0.5
QUOTE_SUFFIX = "_USD"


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
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {pair: 0.0 for pair in self.universe}
        last = prices.iloc[-1]

        # (currency code, foreign-minus-US rate, pair, sign of a long-currency weight)
        currencies: list[tuple[str, float, str, float]] = []
        for pair in self.universe:
            rate = ctx.carry.get(pair)
            if rate is None or not math.isfinite(rate) or not math.isfinite(last[pair]):
                continue
            base, quote = pair.split("_")
            if pair.endswith(QUOTE_SUFFIX):
                currencies.append((base, float(rate), pair, 1.0))
            else:
                currencies.append((quote, -float(rate), pair, -1.0))

        if len(currencies) < 2 * BASKET_SIZE:
            return target

        investment = sorted(currencies, key=lambda c: (-c[1], c[0]))[:BASKET_SIZE]
        remaining = [c for c in currencies if c not in investment]
        funding = sorted(remaining, key=lambda c: (c[1], c[0]))[:BASKET_SIZE]

        for _, _, pair, sign in investment:
            target[pair] = sign * WEIGHT
        for _, _, pair, sign in funding:
            target[pair] = -sign * WEIGHT
        return target
