"""G10 currency value: two-year reversal.

Paper: Berge, T. J., Jordà, Ò. and Taylor, A. M. (2011), "Currency Carry Trades",
NBER International Seminar on Macroeconomics. doi:10.1086/658309

Rules (meta.json "rules"):
1. The universe is nine currencies, each measured against the US dollar: EUR,
   GBP, AUD and NZD through EUR_USD, GBP_USD, AUD_USD and NZD_USD; JPY, CHF,
   CAD, NOK and SEK through USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK.
2. Decide on the last session of each month. The month-end price of a pair is
   its close on the last session of that calendar month.
3. For each currency, compute its spot price change in US dollars from the
   month-end 24 months earlier to the current month-end. For XXX_USD pairs this
   is P_now / P_then - 1. For USD_XXX pairs, invert the quote first, giving
   P_then / P_now - 1. Interest earned or paid is not part of the signal.
4. Rank the nine currencies by this change. Buy the three with the lowest change
   (fell most or rose least) and sell the three with the highest change.
5. Each selected currency gets a notional of one third of NAV, so the long side
   is 100% and the short side 100% (gross exposure 2). The other three
   currencies get zero weight.
6. Translate currency positions into pair weights: for XXX_USD pairs the pair
   weight equals the currency weight (+1/3 long, -1/3 short). For USD_XXX pairs
   the sign is flipped (long the currency is -1/3, short the currency is +1/3).
7. Hold the weights until the next month-end. If any of the nine pairs lacks a
   price 24 month-ends back, hold no positions.

Implementation notes
* Month-end closes are the last close of each calendar month in the window. The
  "month-end 24 months earlier" is that of the calendar month 24 months before
  the decision date's month.
* The decision date's close is the current month-end close. (The engine's one
  forced initial decision is not necessarily a month-end; there the latest close
  stands in for it.)
* Ties are broken by the order of the instruments list: the currencies are
  sorted ascending with a stable sort, so of two equal changes the one listed
  first ranks lower.
* lookback = 560 weekdays covers the 24 months back plus the current month.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL_MONTHS = 24
N_SIDE = 3
CURRENCY_WEIGHT = 1.0 / 3.0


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
    lookback = 560

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        then_month = ctx.date.to_period("M") - SIGNAL_MONTHS
        if then_month not in month_end.index:
            return {}

        now = month_end.iloc[-1][self.universe]
        then = month_end.loc[then_month][self.universe]
        if now.isna().any() or then.isna().any():
            return {}

        # +1 when the pair is XXX_USD, -1 when the currency is the quote (USD_XXX).
        sign = {pair: -1.0 if pair.startswith("USD_") else 1.0 for pair in self.universe}
        change = pd.Series(
            {
                pair: float(now[pair] / then[pair] - 1.0)
                if sign[pair] > 0
                else float(then[pair] / now[pair] - 1.0)
                for pair in self.universe
            }
        )
        ranked = change.sort_values(kind="stable").index

        target = {pair: 0.0 for pair in self.universe}
        for pair in ranked[:N_SIDE]:
            target[pair] = sign[pair] * CURRENCY_WEIGHT
        for pair in ranked[-N_SIDE:]:
            target[pair] = -sign[pair] * CURRENCY_WEIGHT
        return target
