"""G10 carry against the dollar (uncovered interest parity violation).

Paper: Bansal, R. and Shaliastovich, I. (2013), "A Long-Run Risks Explanation of
Predictability Puzzles in Bond and Currency Markets", Review of Financial Studies
26(1), 1-33. doi:10.1093/rfs/hhs108

Rules (meta.json "rules"):
1. Trade nine currency pairs: EUR_USD, GBP_USD, AUD_USD, NZD_USD, USD_JPY,
   USD_CHF, USD_CAD, USD_NOK and USD_SEK.
2. At the last session of each month, read for each pair the annual interest-rate
   difference known on that date, defined as the base currency's rate minus the
   quote currency's rate.
3. If the difference is positive, set the pair's weight to +1/9 (long the base
   currency). If it is negative, set the weight to -1/9 (short the base
   currency). If it is exactly zero or unavailable, set the weight to 0.
4. The effect is to be long each non-dollar currency whose rate is above the US
   rate and short each one whose rate is below it: for USD_JPY, USD_CHF, USD_CAD,
   USD_NOK and USD_SEK the dollar is the base, so a positive pair weight means
   long dollars and short the other currency.
5. Weights are not renormalised or scaled by volatility. Gross exposure is at
   most 1 times NAV, and the net dollar position varies with how many currencies
   yield more or less than the dollar.
6. Hold the positions until the next month-end.

Implementation notes
* ctx.carry[pair] is r(base) - r(quote), the same convention as rule 2, so the
  weight is its sign times 1/9 for every pair, with no extra flip for USD_xxx
  pairs.
* A missing or non-finite difference gives weight 0; the other weights stay at
  1/9.
* The signal needs no price history, so lookback is a single session.
* The engine's one forced initial decision, before the backtest starts, is not a
  month-end; the same rule is applied to the rates known on that date.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = [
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
SLICE = 1.0 / len(PAIRS)


class Strategy(BaseStrategy):
    universe = list(PAIRS)
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target: dict[str, float] = {}
        for pair in self.universe:
            diff = ctx.carry.get(pair)
            if diff is None or not math.isfinite(diff) or diff == 0.0:
                target[pair] = 0.0
            else:
                target[pair] = SLICE if diff > 0.0 else -SLICE
        return target
