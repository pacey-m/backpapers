"""Faber 10-month moving-average timing on China A-shares (ASHR).

Paper: Wang, K. P. (2024), "How Meb Faber Timing Model Inspired Improving
Portfolio Construction in China", Advances in Economics, Management and
Political Sciences 72. doi:10.54254/2754-1169/72/20240658

Rules (meta.json "rules"):
1. Trade one instrument, ASHR (China A-shares, CSI 300).
2. At the last session of each month, take the month-end adjusted close of ASHR
   for the current month and for the nine months before it (10 month-end closes).
3. Compute the simple average of those 10 month-end closes.
4. If the current month-end close is strictly above the average, set the ASHR
   weight to 100% of NAV.
5. Otherwise set the weight to 0% and hold cash, which earns nothing. There are
   no short positions and no leverage.
6. If fewer than 10 month-end closes are available, hold cash.
7. The position is re-evaluated every month-end; the rule is expected to be out
   of the market a substantial part of the time (roughly 40-60% of months).

Implementation notes
* A month-end close is the last available close of each calendar month in the
  window, up to and including the decision date.
* The engine's one forced initial decision, two sessions before OOS_START, is
  not a month-end. There the latest close stands in for the current month-end
  close.
* The expected time out of the market in rule 7 is a description of the outcome,
  not a condition, so nothing in the code enforces it.
* lookback = 260 sessions (about 12 months) always spans at least 10 month-ends
  once that much history exists.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "ASHR"
SMA_MONTHS = 10
INVESTED_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["ASHR"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].dropna()
        month_end = close.groupby(close.index.to_period("M")).last()
        if len(month_end) < SMA_MONTHS:
            return {TICKER: 0.0}
        recent = month_end.iloc[-SMA_MONTHS:]
        above = float(recent.iloc[-1]) > float(recent.mean())
        return {TICKER: INVESTED_WEIGHT if above else 0.0}
