"""Commodity futures momentum (3-month formation, 1-month hold).

Paper: Zhang, H. and Urquhart, A. (2020), "Do momentum and reversal strategies
work in commodity futures? A comprehensive study", Review of Behavioral Finance
12(4), 375-409. doi:10.1108/rbf-05-2019-0067

Rules (meta.json "rules"):
1. Universe: the 23 front-contract commodity futures CL, BZ, NG, RB, HO, GC, SI,
   HG, PL, PA, ZC, ZS, ZW, KE, ZM, ZL, LE, HE, GF, KT, YO, CJ and TT. A market
   takes part at a month-end only if it has a price at that month-end and at the
   month-end three months earlier (our choice).
2. On the last session of each month, compute each market's cumulative return
   over the past 3 months as the current month-end close divided by the
   month-end close three months earlier, minus 1. The most recent month is
   included. The closes are the back-adjusted futures series, so this ratio is
   the compounded return of the held and rolled contracts, with no price gap at
   a roll; no separate roll yield is added.
3. Rank the markets by this return. The winner group is the top 30% and the
   loser group is the bottom 30%. The number in each group is 0.30 times the
   number of ranked markets, rounded to the nearest whole number, which is 7
   when all 23 are available (the rounding is our choice).
4. Go long the winners in equal weights totalling +100% of NAV and short the
   losers in equal weights totalling -100% of NAV, so that the portfolio earns
   the winner return minus the loser return (the 100% per side scaling is our
   choice). All other markets have zero weight.
5. Hold for one month, then rank again and reset the weights at the next
   month-end. No month is skipped between formation and holding, portfolios do
   not overlap, and there are no filters, stops or volatility scaling.

Implementation notes
* A month-end close is the last available close of each calendar month in the
  window, so a close a few sessions stale within the month is accepted, while a
  market with no price in that month is left out. The decision date's month is
  the current month. (On the engine's forced initial decision, which need not be
  a month-end, the latest close stands in for the month-end close.)
* A market is also left out if either close is not positive.
* Group size is 0.30 * N rounded half up, computed in integers.
* Ties in the return are broken by the order of the instrument list.
* With fewer than 4 rankable markets nothing is held.
* Each weight is rounded down at the 12th decimal so that floating-point error
  cannot push gross exposure above 2.0.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 3
GROUP_TENTHS = 3          # each group is 3/10 of the ranked markets
SIDE_EXPOSURE = 1.0       # gross weight of each side, as a fraction of NAV
MIN_MARKETS = 4


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "M"
    lookback = 100

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}

        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) <= FORMATION_MONTHS:
            return target
        now = month_end.iloc[-1]
        then = month_end.iloc[-1 - FORMATION_MONTHS]

        returns: dict[str, float] = {}
        for ticker in self.universe:
            end, start = float(now[ticker]), float(then[ticker])
            if math.isfinite(end) and math.isfinite(start) and end > 0.0 and start > 0.0:
                returns[ticker] = end / start - 1.0
        if len(returns) < MIN_MARKETS:
            return target

        # Best first; the sort is stable, so ties keep the instrument-list order.
        ranked = sorted(returns, key=lambda ticker: -returns[ticker])
        count = (GROUP_TENTHS * len(ranked) + 5) // 10
        weight = math.floor(SIDE_EXPOSURE / count * 1e12) / 1e12

        for ticker in ranked[:count]:
            target[ticker] = weight
        for ticker in ranked[-count:]:
            target[ticker] = -weight
        return target
