"""Moving-average market timing on individual stocks.

Paper: Glabadanidis, P. (2015), "Market Timing With Moving Averages",
International Review of Finance. doi:10.1111/irfi.12052

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time). N is the
   number of members on that date.
2. At each month-end, take the last close of each of the last 12 calendar
   months (the current month-end close and the 11 before it) for each member.
   A member needs all 12 values to be eligible.
3. The 12-month MA is the simple average of those 12 month-end closes.
4. A stock is 'in' if its current month-end close is above its 12-month MA.
5. Target weight of each 'in' stock is 1/N (N includes all members, eligible
   or not). Stocks not 'in' get weight 0 and their slice stays in cash earning
   nothing. The strategy is long only, so total gross is at most 1.
6. Positions are rebalanced monthly to these targets. Expected to be out of the
   market (in cash) roughly 30% of the time in aggregate.

Implementation notes
* Month-end closes are the closes on the last session of each calendar month
  in the window, taken as they are, so a missing price stays missing. The
  decision date's row is always the latest month-end row. (The engine's one
  forced initial decision, two sessions before OOS_START, is not a month-end;
  there the latest close stands in for the current month-end close.)
* A stock with any NaN among its 12 month-end closes is not eligible: it gets
  weight 0 but still counts in N.
* N = number of columns in ``prices`` on the decision date (every column is an
  index member, because the universe has no extra tickers).
* lookback = 280 sessions (about 13 months) always contains 12 month-ends.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MA_MONTHS = 12


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        n_members = prices.shape[1]
        if n_members == 0:
            return {}

        periods = prices.index.to_period("M")
        is_month_end = np.append(periods[1:] != periods[:-1], True)
        month_end = prices.loc[is_month_end].iloc[-MA_MONTHS:]
        if len(month_end) < MA_MONTHS:
            return {}

        eligible = month_end.notna().all(axis=0)
        ma = month_end.mean(axis=0)
        current = month_end.iloc[-1]
        is_in = eligible & (current > ma)

        slice_weight = 1.0 / n_members
        return {str(t): slice_weight for t in sorted(is_in.index[is_in.to_numpy()])}
