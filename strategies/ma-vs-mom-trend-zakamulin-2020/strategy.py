"""10-month moving-average trend rule on US equities (SPY long or cash).

Paper: Zakamulin, V. and Giner, J. (2020), "Trend following with momentum
versus moving averages: a tale of differences", Quantitative Finance.
doi:10.1080/14697688.2020.1716057

Rules (meta.json "rules"):
1. Decide at the last session of each month using SPY adjusted closes.
2. Take the month-end close for the current month and the nine previous months
   (10 month-end closes in total).
3. Compute their simple average (the 10-month moving average).
4. If the current month-end close is strictly above this average, set the SPY
   weight to 1.0 for the next month; otherwise set it to 0 and hold cash, which
   earns nothing.
5. No leverage and no short positions. The rule is expected to be out of the
   market roughly 20-25% of months.

Implementation notes
* A month-end close is the last available close of each calendar month in the
  window. The decision date's close is the last row, so it is the current
  month-end close and the latest of the 10 observations.
* The engine's one forced initial decision (two sessions before OOS_START) is
  not a month-end; there the latest close stands in for the current month-end.
* If fewer than 10 month-ends are available, or a value is missing, hold cash.
  lookback = 260 sessions (about 12 months) normally contains at least 10.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_MONTHS = 10
TICKER = "SPY"


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].dropna()
        if close.empty:
            return {TICKER: 0.0}
        month_end = close.groupby(close.index.to_period("M")).last()
        if len(month_end) < SMA_MONTHS:
            return {TICKER: 0.0}
        sma = float(month_end.iloc[-SMA_MONTHS:].mean())
        current = float(month_end.iloc[-1])
        if not (math.isfinite(sma) and math.isfinite(current)):
            return {TICKER: 0.0}
        return {TICKER: 1.0 if current > sma else 0.0}
