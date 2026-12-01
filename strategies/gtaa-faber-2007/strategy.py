"""Tactical asset allocation with a 10-month moving average (GTAA).

Paper: Faber, M. T. (2007), "A Quantitative Approach to Tactical Asset
Allocation", Journal of Wealth Management 9(4), 69-79. doi:10.3905/jwm.2007.674809

Rules (meta.json "rules"):
1. The portfolio has five equal slices of 20%, one per ETF.
2. At each month-end, compute each ETF's 10-month simple moving average of
   month-end closing prices (the current month-end close and the nine before it).
3. If the ETF's close is above its 10-month average, hold its 20% slice;
   otherwise that slice sits in cash earning the T-bill rate.

Implementation notes
* Month-end closes are the last close of each calendar month in the window. The
  decision date's close is the last row, so it is the "current month-end close".
  (The engine's one forced initial decision, two sessions before OOS_START, is not
  a month-end; there the latest close stands in for it.)
* lookback = 260 sessions (about 12 months) always contains at least 10 month-ends.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_MONTHS = 10
SLICE = 0.20


class Strategy(BaseStrategy):
    universe = ["VTI", "EFA", "IEF", "VNQ", "DBC"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        sma = month_end.iloc[-SMA_MONTHS:].mean()
        close = prices.iloc[-1]
        return {t: (SLICE if close[t] > sma[t] else 0.0) for t in self.universe}
