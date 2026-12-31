"""Cross-sectional 12-1 month momentum across futures markets.

Paper: Hoffman, A. J. (2012), "Stock return anomalies: Evidence from the
Johannesburg Stock Exchange", Investment Analysts Journal.
doi:10.1080/10293523.2012.11082542
(The paper studies JSE shares; applying its rule to futures is our transfer.)

Rules (meta.json "rules"):
1. Universe: the 17 futures ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F,
   ZC=F, ZS=F, ZW=F, LE=F, HE=F, 6E=F, 6J=F, 6B=F and 6A=F (our choice; the
   paper applies the rule to Johannesburg-listed shares).
2. At the last session of each month t, compute each market's momentum as
   P(t-1) / P(t-12) - 1, where P(t-k) is the back-adjusted close on the last
   session of the month k months before t. This is the return from 12 months
   ago to 1 month ago, so the latest month is skipped. A market without both
   prices is left out that month.
3. Rank the eligible markets by momentum and form fifths of equal size. The
   number of markets in each extreme group is the number of eligible markets
   divided by 5, rounded to the nearest integer (3 when all 17 are eligible)
   (our choice for the rounding).
4. Go long the highest-momentum group and short the lowest-momentum group.
   Markets not in either group get zero weight.
5. Weight equally within each group: the long weights sum to +100% of NAV and
   the short weights to -100% of NAV, so gross exposure is 200% (equal
   weighting is one of the paper's two versions; the one unit of notional per
   side is our choice).
6. Hold the positions for one month, then re-rank and reset the weights at the
   next month-end.

Implementation notes
* A month's close is the last available close in that calendar month, so a
  missing close late in a month is filled from earlier in the same month.
* Months are looked up by calendar period relative to the decision date's month.
  (The engine's one forced initial decision is not a month-end; the same months
  t-1 and t-12 are used there.)
* Ties in momentum are broken by instrument order (stable sort).
* If the group size rounds to zero, nothing is held.
* lookback = 300 sessions (about 14 months) always contains month t-12's close.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 12
SKIP_MONTHS = 1
GROUPS = 5
SIDE_EXPOSURE = 1.0


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F", "HG=F",
        "ZC=F", "ZS=F", "ZW=F", "LE=F", "HE=F", "6E=F", "6J=F", "6B=F", "6A=F",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices[self.universe].groupby(prices.index.to_period("M")).last()
        current = ctx.date.to_period("M")
        ends = month_end.reindex([current - SKIP_MONTHS, current - FORMATION_MONTHS])
        momentum = ends.iloc[0] / ends.iloc[1] - 1.0
        momentum = momentum.replace([np.inf, -np.inf], np.nan).dropna()

        target = {ticker: 0.0 for ticker in self.universe}
        group_size = int(round(len(momentum) / GROUPS))
        if group_size < 1:
            return target

        ranked = momentum.sort_values(ascending=False, kind="stable")
        weight = SIDE_EXPOSURE / group_size
        for ticker in ranked.index[:group_size]:
            target[ticker] = weight
        for ticker in ranked.index[-group_size:]:
            target[ticker] = -weight
        return target
