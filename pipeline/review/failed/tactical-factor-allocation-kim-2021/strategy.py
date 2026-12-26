"""Factor momentum allocation across equity style factors (market-hedged).

Paper: Kim, S. (2021), "Tactical factor allocation for multifactor portfolios",
Applied Economics Letters. doi:10.1080/13504851.2021.1893893

Rules (meta.json "rules"):
1. Rebalance on the last session of each month, using adjusted closing prices.
2. The candidate factors are MTUM, VLUE, QUAL, SIZE and USMV. SPY is the market.
3. For each factor ETF, compute its 12-month return: the current month-end close
   divided by the month-end close 12 months earlier, minus 1. No month is
   skipped. Compute the same return for SPY.
4. A factor's relative momentum is its 12-month return minus SPY's 12-month
   return.
5. Select every factor ETF whose relative momentum is strictly positive.
6. If k factors are selected (k of at least 1), give each a weight of +1/k (100%
   long in total) and give SPY a weight of -1.0. All unselected factor ETFs get
   zero.
7. If no factor is selected, or a price needed for the signal is missing for
   every factor, hold no positions (all cash). A factor with a missing price is
   left out of the selection.

Implementation notes
* A month-end close is the last available close in each calendar month of the
  window. The decision date is the last row, so it is the current month-end.
  (On the engine's forced initial decision, which is not a month-end, the latest
  close stands in for it.)
* The signal needs 13 month-end observations; lookback = 300 sessions always
  contains them. With fewer, nothing is held.
* A missing SPY price leaves every relative momentum undefined, so nothing is
  held.
* Both legs are multiplied by 1 - 1e-9, so that floating-point rounding of the
  1/k weights cannot push gross exposure above the limit of 2. This has no
  economic effect.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FACTORS = ["MTUM", "VLUE", "QUAL", "SIZE", "USMV"]
MARKET = "SPY"
MOMENTUM_MONTHS = 12
GROSS_SAFETY = 1.0 - 1e-9


class Strategy(BaseStrategy):
    universe = ["MTUM", "VLUE", "QUAL", "SIZE", "USMV", "SPY"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) <= MOMENTUM_MONTHS:
            return {}

        returns = month_end.iloc[-1] / month_end.iloc[-1 - MOMENTUM_MONTHS] - 1.0
        relative = returns[FACTORS] - returns[MARKET]
        # A NaN compares as False, so factors with a missing price are left out.
        selected = [t for t in FACTORS if relative[t] > 0.0]
        if not selected:
            return {}

        slice_weight = GROSS_SAFETY / len(selected)
        target = {t: (slice_weight if t in selected else 0.0) for t in FACTORS}
        target[MARKET] = -GROSS_SAFETY
        return target
