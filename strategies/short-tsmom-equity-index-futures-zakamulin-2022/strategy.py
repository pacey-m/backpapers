"""Short-term 3-month time-series momentum on equity index futures.

Paper: Zakamulin, V. and Giner, J. (2022), "Time series momentum in the US
stock market: Empirical evidence and theoretical analysis", International
Review of Financial Analysis. doi:10.1016/j.irfa.2022.102173

Rules (meta.json "rules"):
1. Universe: ES=F, NQ=F, RTY=F, YM=F (front contracts, back-adjusted). Decide
   on the last session of each month.
2. For each future compute the trailing 3-month return as the ratio of the
   current month-end adjusted close to the close 3 month-ends earlier (about
   63 sessions) minus 1.
3. If the return is positive, target weight is +0.25; if negative or zero,
   target weight is -0.25.
4. Total gross exposure is 1.0 (always fully invested, long or short per
   contract). Hold until the next month-end rebalance.
5. Expected to be net short a part of the time when trailing returns are
   negative.

Implementation notes
* Month-end closes are the last close of each calendar month in the window.
  The decision date's close is the last row, so it is the "current month-end
  close", and the close 3 month-ends earlier is the fourth-to-last month-end
  row. (The engine's one forced initial decision, two sessions before
  OOS_START, is not a month-end; there the latest close stands in for it.)
* The return is a ratio of back-adjusted prices of the same series, so it is
  a real return of the contracts held.
* lookback = 130 sessions (about 6 months) always contains at least four
  month-end rows.
* A return that cannot be computed (NaN, which the engine's data guarantees
  should prevent) is treated like "not positive", i.e. short, matching rule 3's
  default branch and keeping gross exposure at 1.0.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MONTHS = 3
WEIGHT = 0.25


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "RTY=F", "YM=F"]
    rebalance = "M"
    lookback = 130

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        current = month_end.iloc[-1]
        past = month_end.iloc[-(MONTHS + 1)]
        out: dict[str, float] = {}
        for t in self.universe:
            ret = float(current[t]) / float(past[t]) - 1.0
            positive = math.isfinite(ret) and ret > 0.0
            out[t] = WEIGHT if positive else -WEIGHT
        return out
