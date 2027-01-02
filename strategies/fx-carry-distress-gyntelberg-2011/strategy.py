"""G10 FX carry: long the high-rate currencies, short the low-rate ones.

Paper: Gyntelberg, J. and Schrimpf, A. (2011), "FX strategies in periods of
distress", BIS Quarterly Review, December 2011, 29-38.
https://econpapers.repec.org/article/bisbisqtr/1112e.htm

Rules (meta.json "rules"):
1. The universe is nine currencies measured against the US dollar: EUR, GBP,
   AUD, NZD, JPY, CHF, CAD, NOK and SEK. The dollar is the base for measurement
   and is not ranked itself.
2. On the last session of each month, compute for each currency its annual
   interest rate minus the US rate, as known on that date. For EUR_USD, GBP_USD,
   AUD_USD and NZD_USD this is the pair's interest-rate difference; for USD_JPY,
   USD_CHF, USD_CAD, USD_NOK and USD_SEK it is the pair's difference with the
   sign reversed.
3. Rank the nine currencies on this differential and go long the top quarter,
   which is 2 currencies (25% of 9 rounded to the nearest whole number, our
   choice).
4. Go short the bottom quarter, the 2 currencies with the lowest differential
   (same rounding, our choice).
5. Weight equally within each side and rebalance monthly: each long currency has
   a dollar exposure of +50% of NAV and each short currency -50%, so each side
   totals 100% and gross exposure is 200% (unit size per side is our choice).
   For USD_XXX pairs the pair weight has the opposite sign to the currency
   exposure. All other pairs have zero weight.

Implementation notes
* The differential comes from ctx.carry[pair] = r(base) - r(quote).
* Currencies are ranked from highest to lowest differential with a stable sort,
  so ties keep the order of the instruments list. Longs are the first n of that
  ranking and shorts the last n.
* If fewer than 9 currencies have a valid differential, the valid ones are ranked
  with n = max(1, round(0.25 * count)) per side. Each side still totals 100%, so
  with n = 1 the single currency has 100%. With fewer than 4 valid currencies,
  nothing is held.
* Trading starts at the first month-end: a decision that is not a month-end (the
  engine's forced initial decision) holds nothing.
* Prices are not used, so lookback is 1.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SIDE_FRACTION = 0.25
SIDE_EXPOSURE = 1.0
MIN_VALID = 4
USD_BASE_PREFIX = "USD_"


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
        if not ctx.is_month_end:
            return {}

        # +1 if long the pair means long the foreign currency, -1 for USD_XXX.
        sign = {p: -1.0 if p.startswith(USD_BASE_PREFIX) else 1.0 for p in self.universe}
        differential = {
            p: sign[p] * float(ctx.carry[p])
            for p in self.universe
            if p in ctx.carry and math.isfinite(ctx.carry[p])
        }
        if len(differential) < MIN_VALID:
            return {}

        # sorted() is stable: ties keep the instruments order.
        ranked = sorted(differential, key=lambda p: -differential[p])
        n = max(1, round(SIDE_FRACTION * len(ranked)))
        size = SIDE_EXPOSURE / n

        target = {p: sign[p] * size for p in ranked[:n]}
        target.update({p: -sign[p] * size for p in ranked[-n:]})
        return target
