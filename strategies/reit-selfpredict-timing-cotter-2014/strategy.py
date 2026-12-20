"""Residential REIT self-predictability timing.

Paper: Cotter, J. and Roll, R. W. (2014), "A Comparative Anatomy of Residential
REITs and Private Real Estate Markets: Returns, Risks and Distributional
Characteristics", Real Estate Economics. doi:10.1111/1540-6229.12059

Rules (meta.json "rules"):
1. At each month-end, compute REZ's total return over the past month, from the
   previous month-end close to the current month-end close.
2. If the past-month return is greater than 0, set REZ's weight to 1.0 (long).
   Otherwise set it to 0.0 (cash, earning nothing).
3. Hold the position until the next month-end decision. The strategy is
   expected to be in cash roughly 35-45% of the time.

Implementation notes
* Month-end closes are the last close of each calendar month in the window.
  The decision date's close is the last row, so it is the "current month-end
  close" and the previous calendar month's last close is the "previous
  month-end close". Adjusted closes make this a total return.
* The engine's one forced initial decision (two sessions before OOS_START) is
  not a month-end; there the latest close stands in for the current month-end.
* lookback = 60 sessions always spans at least two month-ends. If fewer than
  two month-end closes are available, or the return is not finite, the
  strategy holds cash.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "REZ"
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["REZ"]
    rebalance = "M"
    lookback = 60

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].dropna()
        month_end = close.groupby(close.index.to_period("M")).last()
        if len(month_end) < 2:
            return {TICKER: 0.0}
        prev, curr = float(month_end.iloc[-2]), float(month_end.iloc[-1])
        if prev <= 0.0 or not math.isfinite(prev) or not math.isfinite(curr):
            return {TICKER: 0.0}
        past_return = curr / prev - 1.0
        return {TICKER: LONG_WEIGHT if past_return > 0.0 else 0.0}
