"""Dollar-neutral G10 carry (top three minus bottom three).

Paper: Daniel, K., Hodrick, R. J. and Lu, Z. (2017), "The Carry Trade: Risks
and Drawdowns", Critical Finance Review. doi:10.1561/104.00000051

Rules (meta.json "rules"):
1. Universe: the nine non-dollar G10 currencies (EUR, GBP, AUD, NZD, JPY, CHF,
   CAD, NOK, SEK), each traded as its pair against USD. The dollar itself is not
   ranked.
2. At the last session of each month, compute for each currency its annual
   interest rate minus the US dollar rate, as known on that date. For EUR_USD,
   GBP_USD, AUD_USD and NZD_USD this is the pair's rate difference (base minus
   quote). For USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK it is the pair's
   rate difference with the sign reversed.
3. Rank the currencies by this difference from highest to lowest. Break exact
   ties by currency code in alphabetical order, the earlier code ranking higher.
4. Go long the three highest-ranked currencies against USD, each with a notional
   of one third of NAV. Go short the three lowest-ranked currencies against USD,
   each with a notional of one third of NAV.
5. Express each position in its pair: for XXX_USD pairs, long currency XXX is a
   weight of +1/3 and short is -1/3. For USD_XXX pairs, long currency XXX is a
   weight of -1/3 on the pair and short is +1/3.
6. The three middle currencies get zero weight. Long and short currency
   notionals are each 100% of NAV, so gross exposure is 200% and net dollar
   exposure is zero.
7. Only currencies with a price and an interest rate on the decision date are
   ranked. If fewer than six are available, hold no positions.
8. Hold the positions until the next month-end, then re-rank and reset to the
   target weights.

Implementation notes
* The rate difference comes from ctx.carry[pair] = r(base) - r(quote).
* The engine's one forced initial decision is not a month-end; the same ranking
  is applied there with the rates known on that date.
* Each position is one third of NAV shrunk by a factor of (1 - 1e-12), so that
  floating-point rounding cannot push gross exposure above 2.
* No price history is used, so lookback is a single row (the decision date).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LEG_SIZE = 3
MIN_CURRENCIES = 6
POSITION = (1.0 / LEG_SIZE) * (1.0 - 1e-12)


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
        target = {pair: 0.0 for pair in self.universe}
        latest = prices.iloc[-1]

        # (negated rate difference vs USD, currency code, pair, direction of the pair)
        ranked: list[tuple[float, str, str, float]] = []
        for pair in self.universe:
            rate_diff = ctx.carry.get(pair)
            if rate_diff is None or not math.isfinite(rate_diff):
                continue
            if pair not in latest.index or not math.isfinite(latest[pair]):
                continue
            base, quote = pair.split("_")
            currency = quote if base == "USD" else base
            direction = -1.0 if base == "USD" else 1.0
            ranked.append((-direction * float(rate_diff), currency, pair, direction))

        if len(ranked) < MIN_CURRENCIES:
            return target

        # Highest rate difference first; exact ties in alphabetical code order.
        ranked.sort()
        for _, _, pair, direction in ranked[:LEG_SIZE]:
            target[pair] = direction * POSITION
        for _, _, pair, direction in ranked[-LEG_SIZE:]:
            target[pair] = -direction * POSITION
        return target
