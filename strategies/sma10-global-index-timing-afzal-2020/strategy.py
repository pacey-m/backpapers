"""10-month SMA timing on global equity index ETFs.

Paper: Afzal, F., Haiying, P., Afzal, F. and Bhatti, F. G. (2020), "Predicting
Time-Lag Stock Return Using Tactical Asset Allocation Trading Strategies Across
Global Stock Indices", International Journal of Financial Research 11(1),
115-122. doi:10.5430/ijfr.v11n1p115

Rules (meta.json "rules"):
1. Universe: SPY, QQQ, DIA, EFA, EEM, EWU, EWN, VGK. Each ETF gets an equal
   slice of 1/8 = 12.5% of NAV.
2. At each month-end session, take the last close of each of the last 10
   calendar months, including the current month-end close (10 month-end
   observations).
3. Compute the simple average of those 10 month-end closes.
4. If the current month-end close is above that average, hold the ETF's 12.5%
   slice long. Otherwise hold 0 in that ETF and leave the slice in cash, which
   earns nothing.
5. No shorting and no leverage: total weight is between 0 and 1. Trades execute
   at the next session's close.
6. Expected to be out of each ETF roughly 20-25% of the time, mostly in bear
   markets.

Implementation notes
* Month-end closes are the last close of each calendar month in the window. The
  decision date's close is the last row, so it is the "current month-end close".
  (The engine's one forced initial decision, two sessions before OOS_START, is
  not a month-end; there the latest close stands in for it.)
* An ETF with fewer than 10 month-end observations (or a missing close) gets 0.
* lookback = 260 sessions (about 12 months) always contains at least 10
  calendar months.
* Rule 6 is a descriptive expectation, not a trading rule; nothing implements it.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_MONTHS = 10
SLICE = 1.0 / 8.0


class Strategy(BaseStrategy):
    universe = ["SPY", "QQQ", "DIA", "EFA", "EEM", "EWU", "EWN", "VGK"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        out: dict[str, float] = {}
        for t in self.universe:
            series = month_end[t].dropna()
            close = float(prices[t].iloc[-1])
            if len(series) < SMA_MONTHS or not math.isfinite(close):
                out[t] = 0.0
                continue
            sma = float(series.iloc[-SMA_MONTHS:].mean())
            out[t] = SLICE if close > sma else 0.0
        return out
