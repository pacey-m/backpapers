"""Cross-asset futures momentum (12-1 month, long-short thirds).

Paper: Guerard, J. B., Xu, G. and Gultekin, M. N. (2012), "Investing with
Momentum: The Past, Present, and Future", The Journal of Investing 21(1).
doi:10.3905/joi.2012.21.1.068

Rules (meta.json "rules"):
1. Universe: the 21 futures ES=F, NQ=F, RTY=F, ZT=F, ZN=F, ZB=F, CL=F, NG=F,
   GC=F, SI=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F, 6E=F, 6J=F, 6B=F, 6A=F and
   6C=F, using the back-adjusted front-contract series.
2. Decide on the last session of each month t. The month-end price of a market
   for a month is its last available close in that calendar month.
3. For each market compute the momentum signal as (price at month-end t-1) /
   (price at month-end t-12) - 1. This covers 11 months and skips the most
   recent month.
4. A market is eligible only if it has month-end prices for both t-12 and t-1
   and a price in month t. Let N be the number of eligible markets and
   K = floor(N / 3), which is 7 when all 21 are eligible.
5. Rank the eligible markets by the signal. Go long the K highest, each with
   weight +1/K, and short the K lowest, each with weight -1/K (100% long and
   100% short notional, gross exposure 2).
6. All other markets get weight 0. If K is 0, hold no positions.
7. Positions are held until the next month-end, when the ranking and weights are
   recomputed.

Implementation notes
* The decision date closes month t, so in the month-end table the last row is
  month t, the row before it is t-1 and the 13th row from the end is t-12.
  (On the engine's forced initial decision, which is not a month-end, the
  latest close stands in for month t.)
* Ties in the signal are broken by universe order (stable sort).
* Weights are scaled by (1 - 1e-9) only so that floating-point rounding cannot
  push gross exposure above 2.
* lookback = 280 sessions reaches back to the month-end of t-12.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

UNIVERSE = [
    "ES=F", "NQ=F", "RTY=F",
    "ZT=F", "ZN=F", "ZB=F",
    "CL=F", "NG=F",
    "GC=F", "SI=F", "HG=F",
    "ZC=F", "ZS=F", "ZW=F",
    "LE=F", "HE=F",
    "6E=F", "6J=F", "6B=F", "6A=F", "6C=F",
]
FORMATION_MONTHS = 12
SKIP_MONTHS = 1
FRACTION_DIVISOR = 3
ROUNDING_SCALE = 1.0 - 1e-9


class Strategy(BaseStrategy):
    universe = list(UNIVERSE)
    rebalance = "M"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in UNIVERSE}

        month_end = prices[UNIVERSE].groupby(prices.index.to_period("M")).last()
        if len(month_end) < FORMATION_MONTHS + 1:
            return target

        start = month_end.iloc[-(FORMATION_MONTHS + 1)]
        end = month_end.iloc[-(SKIP_MONTHS + 1)]
        current = month_end.iloc[-1]

        signal = end / start - 1.0
        eligible = signal[np.isfinite(signal) & current.notna()]

        count = len(eligible) // FRACTION_DIVISOR
        if count == 0:
            return target

        ranked = eligible.sort_values(ascending=False, kind="stable")
        size = ROUNDING_SCALE / count
        for ticker in ranked.index[:count]:
            target[ticker] = float(size)
        for ticker in ranked.index[-count:]:
            target[ticker] = float(-size)
        return target
