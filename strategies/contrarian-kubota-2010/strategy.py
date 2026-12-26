"""One-year contrarian long-short in individual stocks.

Paper: Kubota, K. and Takehara, H. (2010), "Expected Return, Liquidity Risk, and
Contrarian Strategy: Evidence from the Tokyo Stock Exchange", Managerial Finance.
doi:10.1108/03074351011056518

Rules (meta.json "rules"):
1. Decide on the last session of each month, using the S&P 500 members as of
   that date.
2. For each member, take its adjusted close on the last session of each month.
   Its past-year return is the current month-end close divided by the month-end
   close 12 months earlier, minus 1. No recent month is skipped.
3. Only rank stocks that have a valid close both at the current month-end and at
   the month-end 12 months earlier.
4. Sort the eligible stocks by past-year return and let n be the number of
   eligible stocks divided by 5, rounded down.
5. Buy the n stocks with the lowest past-year return (the losers), each with
   weight +1/n, for a total long exposure of 100% of NAV.
6. Short the n stocks with the highest past-year return (the winners), each with
   weight -1/n, for a total short exposure of 100% of NAV.
7. All other stocks get zero weight. Hold until the next month-end, when the
   portfolios are fully re-formed.

Implementation notes
* The columns of ``prices`` are the index members on the decision date.
* A month-end close is the close on the last session of each calendar month in
  the window. A stock with no price on that session is not filled from an
  earlier day; it is left out of the ranking.
* The decision date's row is the current month-end. The engine's one forced
  initial decision is not a month-end; there the latest close stands in for it.
* If the window holds fewer than 13 month-ends, or n is 0, all weights are zero.
* Equal past-year returns are ordered by ticker.
* lookback = 280 sessions always reaches the month-end 12 months earlier.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 12
BUCKETS = 5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        is_month_last = ~prices.index.to_period("M").duplicated(keep="last")
        month_end = prices.loc[is_month_last]
        if len(month_end) <= FORMATION_MONTHS:
            return {}

        current = month_end.iloc[-1]
        earlier = month_end.iloc[-1 - FORMATION_MONTHS]
        valid = (current > 0) & (earlier > 0)
        past_return = current[valid] / earlier[valid] - 1.0

        # Order by ticker first so that the stable sort breaks ties by ticker.
        ranked = past_return.sort_index().sort_values(kind="stable")
        n = len(ranked) // BUCKETS
        if n == 0:
            return {}

        weight = 1.0 / n
        targets = {ticker: weight for ticker in ranked.index[:n]}
        targets.update({ticker: -weight for ticker in ranked.index[-n:]})
        return targets
