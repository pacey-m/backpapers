"""Trend-filtered momentum on commodity, Treasury and currency futures.

Paper: ap Gwilym, O., Clare, A., Seaton, J. and Thomas, S. H. (2010), "Price and
Momentum as Robust Tactical Approaches to Global Equity Investing", The Journal
of Investing 19(3). doi:10.3905/joi.2010.19.3.080
(The paper studies equity indices; applying the rule to futures is an extension.)

Rules (meta.json "rules"):
1. Decide on the last session of each month. For every future, take the
   month-end closes (the last available close in each calendar month) of the
   back-adjusted price series, including the current decision date.
2. A market is eligible if it has at least 13 month-end closes and a price on
   the decision date. Its momentum is the current month-end close divided by the
   month-end close 12 months earlier, minus 1.
3. Rank the eligible markets by momentum, highest first. Select the top quarter:
   K = the number of eligible markets divided by 4, rounded to the nearest whole
   number with halves rounded up, and at least 1 (K = 5 when all 20 are
   eligible). Ties are broken by the order of the instrument list.
4. Trend filter: for each selected market, compute the simple average of its
   last 10 month-end closes (the current one and the nine before it).
5. If a selected market's current close is strictly above that average, hold it
   long with a notional weight of 1/K of NAV (20% when K = 5). Otherwise leave
   its slot in cash. An empty slot is not passed to the next-ranked market or
   shared among the others.
6. All unselected markets have weight 0. There are no short positions and no
   leverage (total notional is at most 100% of NAV), and weights are reset to
   these targets at each monthly rebalance.

Implementation notes
* Month-end closes form a calendar-month grid, so "12 months earlier" is the
  13th row from the end. A market with no close in that month is not eligible.
* A month with no close inside the 10-month window is left out of the average.
* The engine's one forced initial decision is not a month-end; there the latest
  close stands in for the current month-end close.
* lookback = 300 sessions (about 14 months) always covers 13 month-ends.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MOMENTUM_MONTHS = 12
SMA_MONTHS = 10
SELECT_DIVISOR = 4


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "NG=F",
        "GC=F", "SI=F", "HG=F",
        "ZC=F", "ZS=F", "ZW=F",
        "LE=F", "HE=F",
        "ZT=F", "ZF=F", "ZN=F", "ZB=F",
        "6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        close = prices.iloc[-1]

        # Built in instrument-list order, which the stable sort keeps for ties.
        momentum: dict[str, float] = {}
        for ticker in self.universe:
            series = month_end[ticker]
            if pd.isna(close[ticker]) or series.count() < MOMENTUM_MONTHS + 1:
                continue
            change = float(series.iloc[-1] / series.iloc[-1 - MOMENTUM_MONTHS] - 1.0)
            if math.isfinite(change):
                momentum[ticker] = change

        target = {ticker: 0.0 for ticker in self.universe}
        if not momentum:
            return target

        k = max(1, int(math.floor(len(momentum) / SELECT_DIVISOR + 0.5)))
        ranked = sorted(momentum, key=lambda ticker: -momentum[ticker])
        for ticker in ranked[:k]:
            average = float(month_end[ticker].iloc[-SMA_MONTHS:].mean())
            if float(close[ticker]) > average:
                target[ticker] = 1.0 / k
        return target
