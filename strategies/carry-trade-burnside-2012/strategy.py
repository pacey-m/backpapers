"""Equal-weighted dollar carry trades.

Paper: Burnside, C., Eichenbaum, M. S. and Rebelo, S. (2012), "Understanding
the profitability of currency-trading strategies", NBER Reporter 2012(3),
10-14. http://hdl.handle.net/10419/103224

Rules (meta.json "rules"):
1. The universe is nine foreign currencies, each against the US dollar as home
   currency: AUD_USD, EUR_USD, GBP_USD, NZD_USD, USD_CAD, USD_CHF, USD_JPY,
   USD_NOK and USD_SEK.
2. Decide on the last session of each month. Trades execute at the next
   session's close (our choice of timing), and positions are held until the
   next monthly rebalance.
3. For each foreign currency, take its annual interest rate minus the US dollar
   rate on the decision date. If the difference is positive, be long the foreign
   currency against the dollar. If it is negative, be short the foreign currency
   (long dollars). If it is zero or missing, hold no position in that currency
   (our choice).
4. Give every currency the same absolute weight of 1/9 of NAV, so gross exposure
   is at most 1. A long foreign-currency position is a positive weight on
   AUD_USD, EUR_USD, GBP_USD or NZD_USD and a negative weight on USD_CAD,
   USD_CHF, USD_JPY, USD_NOK or USD_SEK. A short position has the opposite sign.
   No volatility scaling or filter is applied, and the slice of a currency with
   no position stays unused.

Implementation notes
* ctx.carry[pair] is r(base) - r(quote). For X_USD pairs this is already the
  foreign rate minus the USD rate; for USD_X pairs its sign is flipped. The same
  orientation turns the position in the foreign currency into a pair weight.
* The divisor is always 9, so a currency with no position leaves its slice unused.
* Every decision returns the full target weights. The signal needs no price
  history, so lookback is 1. The engine's forced initial decision (not a
  month-end) applies the same rule to the rates known on that date.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = [
    "AUD_USD",
    "EUR_USD",
    "GBP_USD",
    "NZD_USD",
    "USD_CAD",
    "USD_CHF",
    "USD_JPY",
    "USD_NOK",
    "USD_SEK",
]
SLICE = 1.0 / len(PAIRS)


class Strategy(BaseStrategy):
    universe = list(PAIRS)
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target: dict[str, float] = {}
        for pair in self.universe:
            # +1 if the foreign currency is the base (X_USD), -1 if the dollar is (USD_X).
            orientation = 1.0 if pair.endswith("_USD") else -1.0
            differential = orientation * float(ctx.carry.get(pair, math.nan))  # foreign rate - USD rate
            if differential > 0.0:
                position = 1.0
            elif differential < 0.0:
                position = -1.0
            else:  # zero or missing (NaN)
                position = 0.0
            target[pair] = orientation * position * SLICE if position else 0.0
        return target
