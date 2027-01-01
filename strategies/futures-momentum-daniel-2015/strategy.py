"""Cross-asset futures momentum (up minus down).

Paper: Daniel, K. and Hirshleifer, D. A. (2015), "Overconfident Investors,
Predictable Returns, and Excessive Trading", Journal of Economic Perspectives
29(4), 61-88. doi:10.1257/jep.29.4.61

Rules (meta.json "rules"):
1. Trade 35 front-month futures (our choice of markets): ES, NQ, YM; ZT, ZF, ZN,
   ZB, UB; CL, BZ, NG, RB, HO; GC, SI, HG, PL, PA; ZC, ZS, ZW, KE, ZM, ZL; LE,
   HE, GF; 6E, 6J, 6B, 6A, 6C, 6S, 6M, 6N.
2. At each month-end, compute each market's past 12-month return as its latest
   month-end close divided by the month-end close 12 months earlier, minus 1,
   using back-adjusted prices and skipping no month. Markets with a positive
   return are winners and those with a negative return are losers. A market with
   a zero return or without 12 months of history gets no position.
3. Form a zero-investment portfolio: the winners share a total weight of +100% of
   NAV equally, and the losers share a total weight of -100% of NAV equally
   (equal weighting within each side is our choice). If either side is empty,
   hold no positions that month (our choice).
4. Rebalance on the last session of every month and hold the weights until the
   next month-end (monthly formation and one-month holding are our choice).

Implementation notes
* A month-end close is the last available close of each calendar month in the
  window, so 13 month-end observations give the 12-month return. A market with
  no close in either the latest month or the month 12 months earlier is excluded.
* The engine's one forced initial decision is not a month-end; there the latest
  close stands in for the current month-end close.
* Each side's total is set a negligible amount (1e-12) below 100% so that
  floating-point rounding cannot push gross exposure above 2.
* lookback = 300 sessions (about 14 months) always contains the 13 month-ends.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

RETURN_MONTHS = 12
SIDE_GROSS = 1.0 - 1e-12


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "YM=F",
        "ZT=F", "ZF=F", "ZN=F", "ZB=F", "UB=F",
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F", "6M=F", "6N=F",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) <= RETURN_MONTHS:
            return target

        past = month_end.iloc[-1] / month_end.iloc[-1 - RETURN_MONTHS] - 1.0
        # A NaN return fails both comparisons, so that market gets no position.
        winners = [ticker for ticker in self.universe if past[ticker] > 0.0]
        losers = [ticker for ticker in self.universe if past[ticker] < 0.0]
        if not winners or not losers:
            return target

        for ticker in winners:
            target[ticker] = SIDE_GROSS / len(winners)
        for ticker in losers:
            target[ticker] = -SIDE_GROSS / len(losers)
        return target
