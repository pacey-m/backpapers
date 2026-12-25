"""10-month moving-average timing for a Turkish investor's asset mix.

Paper: Memisoglu, A. (2026), "Does trend-following protect real wealth under
high inflation? Evidence from Turkey", Zenodo (working paper).
doi:10.5281/zenodo.25498563

Rules (meta.json "rules"):
1. The portfolio has four equal slices of 25%, one each for TUR, SPY, EMLC and
   GLD.
2. Rebalance on the last session of each month.
3. For each ETF, take the adjusted close on the last session of each calendar
   month, using the decision date's close as the current month's value.
4. Compute the 10-month simple moving average as the mean of the latest 10
   month-end values (the current one and the nine before it).
5. If the current close is strictly above its 10-month average, set that ETF's
   weight to 25%; otherwise set it to 0.
6. If an ETF has fewer than 10 month-end values available, set its weight to 0.
7. Slices that are not invested stay in cash. They are not moved to the other
   ETFs, and there is no leverage or short selling.

Implementation notes
* A month-end value is the last non-missing close of each calendar month in the
  window. The decision date is the last row, so its close is the current value.
* The engine's one forced initial decision, two sessions before OOS_START, is
  not a month-end; there the latest close stands in for the current month.
* Each ETF is evaluated independently. Uninvested cash earns nothing.
* lookback = 220 sessions always reaches the ninth month-end before the current
  month.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_MONTHS = 10
SLICE = 0.25


class Strategy(BaseStrategy):
    universe = ["TUR", "SPY", "EMLC", "GLD"]
    rebalance = "M"
    lookback = 220

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        target: dict[str, float] = {}
        for ticker in self.universe:
            values = month_end[ticker].dropna()
            if len(values) < SMA_MONTHS:
                target[ticker] = 0.0
                continue
            sma = float(values.iloc[-SMA_MONTHS:].mean())
            close = float(prices[ticker].iloc[-1])
            target[ticker] = SLICE if close > sma else 0.0
        return target
