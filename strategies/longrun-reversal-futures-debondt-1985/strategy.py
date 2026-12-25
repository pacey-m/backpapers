"""Long-run reversal across futures markets.

Paper: De Bondt, W. F. M. and Thaler, R. H. (1985), "Does the Stock Market
Overreact?", The Journal of Finance 40(3), 793-805. doi:10.2307/2327804

Rules (meta.json "rules"):
1. Universe: ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, SI=F, HG=F, ZC=F, ZS=F,
   ZW=F, LE=F, HE=F, 6E=F, 6J=F, 6B=F, 6A=F, 6C=F (front contracts,
   back-adjusted daily prices).
2. Decide on the last session of each month. For each market, take the last
   available close of each calendar month as its month-end price.
3. Signal: the cumulative return over the past 30 months, equal to the current
   month-end price divided by the month-end price 30 months earlier, minus 1.
   No recent month is skipped.
4. A market is eligible only if it has both of these month-end prices. Let N be
   the number of eligible markets and K the integer part of N/3 (K = 6 when all
   19 are eligible). If N is below 6, hold no positions.
5. Rank eligible markets by the signal. Go long the K markets with the lowest
   returns, each with weight +1/K. Short the K markets with the highest returns,
   each with weight -1/K.
6. All other markets get weight 0. Total long exposure is 100% of NAV and total
   short exposure is 100% of NAV (gross 2).
7. Hold until the next month-end, then rank and reset the weights again.

Implementation notes
* "30 months earlier" is the calendar month 30 months before the decision date's
  month, not the 30th row back.
* The decision date's month supplies the current month-end price. (The engine's
  one forced initial decision is not a month-end; there the latest close of that
  month stands in for it.)
* Ties are broken by the order of the universe list (stable sort).
* Weights are multiplied by 0.999999 so that floating-point rounding cannot push
  gross exposure above the limit of 2.
* lookback = 680 sessions (about 32 months) always reaches the month-end 30
  months before the decision date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 30
MIN_ELIGIBLE = 6
GROUPS = 3
SHRINK = 0.999999


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F", "SI=F", "HG=F",
        "ZC=F", "ZS=F", "ZW=F", "LE=F", "HE=F", "6E=F", "6J=F", "6B=F", "6A=F",
        "6C=F",
    ]
    rebalance = "M"
    lookback = 680

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices[self.universe].groupby(prices.index.to_period("M")).last()
        current = month_end.index[-1]
        past = current - FORMATION_MONTHS
        if past not in month_end.index:
            return {}

        signal = month_end.loc[current] / month_end.loc[past] - 1.0
        signal = signal[np.isfinite(signal)]
        eligible = len(signal)
        if eligible < MIN_ELIGIBLE:
            return {}

        k = eligible // GROUPS
        ranked = signal.sort_values(kind="stable")
        size = SHRINK / k

        target = {ticker: 0.0 for ticker in self.universe}
        for ticker in ranked.index[:k]:
            target[ticker] = float(size)
        for ticker in ranked.index[-k:]:
            target[ticker] = float(-size)
        return target
