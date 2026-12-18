"""Short-term time series momentum on the S&P 500.

Paper: Zakamulin, V. and Giner, J. (2022), "Time series momentum in the US
stock market: Empirical evidence and theoretical analysis", International
Review of Financial Analysis. doi:10.1016/j.irfa.2022.102173

Rules (meta.json "rules"):
1. At each month-end session, compute the 3-month return of SPY as
   close(t) / close(t-3 months, i.e. the month-end close three month-ends
   earlier) - 1.
2. If that return is greater than 0, set the SPY weight to 1.0 for the next
   month.
3. Otherwise set the SPY weight to 0 and hold cash, which earns nothing.
4. The strategy is long-only. It is expected to be in cash roughly 25-30% of
   the time.

Implementation notes
* Month-end closes are the last close of each calendar month in the window.
  The decision date's close is the last row, so it is the "current month-end
  close"; the close three month-ends earlier is the fourth-to-last of these.
  (The engine's one forced initial decision, two sessions before OOS_START, is
  not a month-end; there the latest close stands in for the current month-end.)
* If fewer than 4 month-end closes are available, or a price is missing or not
  positive, the strategy holds cash.
* lookback = 100 sessions (about 4.7 months) always contains at least 4
  month-ends.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MOMENTUM_MONTHS = 3
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "M"
    lookback = 100

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices["SPY"].dropna()
        month_end = close.groupby(close.index.to_period("M")).last()
        if len(month_end) < MOMENTUM_MONTHS + 1:
            return {"SPY": 0.0}
        current = float(month_end.iloc[-1])
        past = float(month_end.iloc[-(MOMENTUM_MONTHS + 1)])
        if not (math.isfinite(current) and math.isfinite(past)) or past <= 0.0:
            return {"SPY": 0.0}
        ret = current / past - 1.0
        return {"SPY": LONG_WEIGHT if ret > 0.0 else 0.0}
