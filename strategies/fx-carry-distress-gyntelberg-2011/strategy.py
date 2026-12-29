"""G10 currency carry trade, top quarter minus bottom quarter.

Paper: Gyntelberg, J. and Schrimpf, A. (2011), "FX strategies in periods of
distress", BIS Quarterly Review, December 2011, 29-39.

Rules (meta.json "rules"):
1. Decide on the last session of each month and hold the positions until the
   next month-end. The universe is the nine non-dollar G10 currencies (EUR, GBP,
   AUD, NZD, JPY, CHF, CAD, NOK, SEK), each measured against the US dollar.
2. The signal for each currency is its annual interest rate minus the US rate on
   the decision date, the counterpart of the forward discount. For EUR_USD,
   GBP_USD, AUD_USD and NZD_USD this is the pair's rate difference. For USD_JPY,
   USD_CHF, USD_CAD, USD_NOK and USD_SEK it is the pair's rate difference with
   the sign reversed. Currencies with no rate or price on that date are left out.
3. Rank the currencies on the signal and take long positions against the dollar
   in the 25% with the highest values. With nine currencies this is 2 (25%
   rounded to the nearest whole number, our choice).
4. Take short positions against the dollar in the 25% of currencies with the
   lowest values (2 with nine currencies).
5. Weight equally within each side. With 2 per side, each long currency is +50%
   of NAV and each short currency -50%, so each side totals 100% (our choice of
   leg size). A long currency position is a positive weight on XXX_USD or a
   negative weight on USD_XXX, and a short position is the reverse. All other
   pairs get zero. There is no volatility scaling, stop or trend filter.

Implementation notes
* ctx.carry[pair] is r(base) - r(quote). The foreign currency is the base of
  XXX_USD (sign +1) and the quote of USD_XXX (sign -1), so sign * carry is
  always the foreign rate minus the US rate. The same sign turns a position in
  the currency into a position in the pair.
* The number per side is floor(N * 0.25 + 0.5), where N is the number of
  currencies with a rate and a price. If it is 0, nothing is held.
* There is one ranking, highest signal first, with ties kept in the order of
  the instruments list. Longs are its first n and shorts its last n, so a
  currency is never on both sides.
* Full target weights are returned at every decision, including the engine's
  forced first decision, which need not be a month-end.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

FRACTION = 0.25
SIDE_GROSS = 1.0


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
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]

        # +1 if the foreign currency is the pair's base, -1 if it is the quote.
        sign = {pair: 1.0 if pair.endswith("_USD") else -1.0 for pair in self.universe}

        signal: dict[str, float] = {}
        for pair in self.universe:
            rate_diff = ctx.carry.get(pair)
            if rate_diff is None or not math.isfinite(rate_diff):
                continue
            if pair not in close.index or not math.isfinite(close[pair]):
                continue
            signal[pair] = sign[pair] * float(rate_diff)

        target = {pair: 0.0 for pair in self.universe}
        n = int(math.floor(len(signal) * FRACTION + 0.5))
        if n == 0:
            return target

        # sorted() is stable, so ties stay in instruments-list order.
        ranked = sorted(signal, key=lambda pair: -signal[pair])
        leg = SIDE_GROSS / n
        for pair in ranked[:n]:
            target[pair] = sign[pair] * leg
        for pair in ranked[-n:]:
            target[pair] = -sign[pair] * leg
        return target
