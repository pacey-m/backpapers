"""Dollar-neutral G10 carry trade (above vs below the median interest rate).

Paper: Daniel, K., Hodrick, R. J. and Lu, Z. (2017), "The Carry Trade: Risks
and Drawdowns", Critical Finance Review. doi:10.1561/104.00000051

Rules (meta.json "rules"):
1. The universe is the nine non-dollar G10 currencies (EUR, GBP, AUD, NZD, JPY,
   CHF, CAD, NOK, SEK), each traded against the US dollar.
2. Rebalance once a month, on the last session of each month, and hold the
   positions until the next month-end.
3. On the decision date, take each of the nine currencies' interest rate
   (measured as its annual rate difference against the dollar) and compute the
   median of the nine. The US dollar's own rate is not part of the median.
4. Go long against the dollar every currency whose rate is strictly above the
   median, and short against the dollar every currency whose rate is strictly
   below it. This is normally four longs and four shorts. A currency whose rate
   equals the median gets zero weight.
5. Each long or short position is 1/9 of NAV in notional, the same size as in
   the authors' nine-currency equal-weighted carry trade. Gross exposure is
   normally 8/9, with no volatility scaling or other filter.

Implementation notes
* A currency's rate against the dollar is ctx.carry[X_USD] when the dollar is the
  quote, and -ctx.carry[USD_X] when the dollar is the base. For the USD_X pairs,
  long the foreign currency is a negative weight on the pair.
* Rates within TIE_TOLERANCE of the median count as equal to it.
* If a rate is missing, the median is taken over the available currencies and
  each position is 1/N, where N is the number available. The missing currency
  gets zero weight. With no rates at all, nothing is held.
* The engine's one forced initial decision, before the out-of-sample start, may
  not be a month-end. The same rule is applied there with the rates known on that
  date, so the portfolio is invested when reporting starts.
* The signal uses only ctx.carry, so a short price window is enough.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

# Pairs quoted as X_USD: long the currency is a positive weight.
USD_QUOTE_PAIRS = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD"]
# Pairs quoted as USD_X: long the currency is a negative weight.
USD_BASE_PAIRS = ["USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"]
TIE_TOLERANCE = 1e-12


class Strategy(BaseStrategy):
    universe = USD_QUOTE_PAIRS + USD_BASE_PAIRS
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        # +1 if a positive pair weight is long the foreign currency, else -1.
        direction = {pair: 1.0 if pair in USD_QUOTE_PAIRS else -1.0 for pair in self.universe}

        # Each available currency's rate minus the US dollar rate.
        rates: dict[str, float] = {}
        for pair in self.universe:
            carry = ctx.carry.get(pair)
            if carry is not None and math.isfinite(carry):
                rates[pair] = direction[pair] * float(carry)

        target = {pair: 0.0 for pair in self.universe}
        if not rates:
            return target

        median = float(np.median(list(rates.values())))
        size = 1.0 / len(rates)
        for pair, rate in rates.items():
            gap = rate - median
            if gap > TIE_TOLERANCE:
                target[pair] = direction[pair] * size
            elif gap < -TIE_TOLERANCE:
                target[pair] = -direction[pair] * size
        return target
