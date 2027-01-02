"""G10 carry trade: three high-rate against three low-rate currencies.

Paper: Dreher, F., Gräb, J. and Kostka, T. (2019), "From carry trades to curvy
trades", The World Economy. doi:10.1111/twec.12877

Rules (meta.json "rules"):
1. The universe is the nine non-dollar G10 currencies, each against the US
   dollar: EUR, GBP, AUD, NZD, JPY, CHF, CAD, NOK and SEK.
2. On the last session of each month, compute each currency's forward discount
   against the dollar as its annual interest rate minus the US rate, known on
   that date. For pairs quoted as USD_XXX, reverse the sign of the pair's rate
   difference so that it is always the foreign rate minus the US rate.
3. Rank the nine currencies on this difference. The three highest form the long
   (investment) side, the three lowest form the short (funding) side, and the
   middle three are not held. Equal values are ordered by currency code (our
   choice).
4. Both sides are equally weighted and of equal size: +1/3 of NAV in each long
   currency and -1/3 of NAV in each short currency (gross exposure 200%, no net
   dollar position). A long position in a currency quoted as USD_XXX is a
   negative weight on that pair, and a short position is a positive weight.
5. Hold the positions for one month, then rank again and reset to equal weights
   at the next month-end. There is no filter, stop or volatility scaling.

Implementation notes
* ctx.carry[pair] is r(base) - r(quote). It is used as given for XXX_USD pairs
  and negated for USD_XXX pairs.
* Currencies are sorted ascending by (rate difference rounded to 8 decimals,
  currency code). The first three are short and the last three are long, so the
  code also decides ties at the boundary of a side.
* A currency without a rate or a price on the decision date is left out of the
  ranking. Three are still taken per side if at least six remain; otherwise the
  portfolio is in cash.
* The engine's one forced initial decision, before the backtest starts, may not
  be a month-end. It uses the rates and prices known on that date.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

# currency code: (pair, sign that turns a currency position or rate difference into the pair's)
CURRENCIES = {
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
PER_SIDE = 3
POSITION = 1.0 / PER_SIDE


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD", "USD_JPY",
                "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        latest = prices.iloc[-1]
        ranking: list[tuple[float, str]] = []
        for code, (pair, sign) in CURRENCIES.items():
            rate_diff = ctx.carry.get(pair)
            if rate_diff is None or not math.isfinite(rate_diff) or not math.isfinite(latest[pair]):
                continue
            ranking.append((round(sign * float(rate_diff), 8), code))

        target = {pair: 0.0 for pair in self.universe}
        if len(ranking) < 2 * PER_SIDE:
            return target

        ranking.sort()
        for side, members in ((-1.0, ranking[:PER_SIDE]), (1.0, ranking[-PER_SIDE:])):
            for _, code in members:
                pair, sign = CURRENCIES[code]
                target[pair] = side * sign * POSITION
        return target
