"""G10 dollar carry trade.

Paper: Daniel, K., Hodrick, R. J. and Lu, Z. (2017), "The Carry Trade: Risks and
Drawdowns", Critical Finance Review. doi:10.1561/104.00000051

Rules (meta.json "rules"):
1. Trade the nine non-dollar G10 currencies (EUR, GBP, AUD, NZD, JPY, CHF, CAD,
   NOK, SEK), each against USD. Decide at the last session of each month and
   hold the positions until the next month-end.
2. On each decision date, compute for each foreign currency its interest-rate
   difference to the dollar (foreign annual short rate minus US rate). For pairs
   quoted USD_XXX, flip the sign of the pair's base-minus-quote difference.
3. Take the median of these nine differences (the fifth value when sorted). This
   is the median foreign interest rate, with the dollar left out, minus the US
   rate.
4. If the median is strictly above zero (the median foreign rate exceeds the US
   rate), go long every one of the nine foreign currencies with 1/9 of NAV each:
   positive weight on EUR_USD, GBP_USD, AUD_USD and NZD_USD, and negative weight
   on USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK.
5. If the median is zero or below (the US rate is at or above the median foreign
   rate), do the opposite: short every foreign currency with 1/9 of NAV each,
   which is long the dollar.
6. Use every currency that has data, with equal weights of 1/N, where N is the
   number available (normally nine). Gross exposure is 100% of NAV, with no
   volatility scaling, filter or stop.

Implementation notes
* ctx.carry[pair] is r(base) - r(quote), so foreign minus US is the pair's value
  for XXX_USD and its negative for USD_XXX.
* A currency "has data" when it has both a rate difference and a price on the
  decision date. Others are left out of the median and the weights.
* With an even N, the median is the mean of the two middle values.
* If no currency has data, hold nothing.
* The engine's forced initial decision is not a month-end; the same rule is
  applied there.
* No price history is used, so lookback is only a few sessions.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

USD_QUOTED = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD"]  # foreign currency is the base
USD_BASED = ["USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"]  # foreign currency is the quote


class Strategy(BaseStrategy):
    universe = USD_QUOTED + USD_BASED
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        # +1 if a positive pair weight is long the foreign currency, else -1.
        direction: dict[str, float] = {}
        diffs: list[float] = []
        for pair in self.universe:
            carry = ctx.carry.get(pair)
            if carry is None or not math.isfinite(carry) or not math.isfinite(close[pair]):
                continue
            sign = 1.0 if pair in USD_QUOTED else -1.0
            direction[pair] = sign
            diffs.append(sign * float(carry))

        if not diffs:
            return {}

        position = 1.0 if float(np.median(diffs)) > 0.0 else -1.0
        size = 1.0 / len(diffs)
        return {pair: position * sign * size for pair, sign in direction.items()}
