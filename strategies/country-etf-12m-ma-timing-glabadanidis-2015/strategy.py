"""Country ETF 12-month moving average timing.

Paper: Glabadanidis, P. (2015), "Market Timing With Moving Averages",
International Review of Finance. doi:10.1111/irfi.12052

Rules (meta.json "rules"):
1. Universe: EWJ, EWG, EWU, EWC, EWA, EWQ, EWH. Each ETF has a fixed slice of
   1/7 of NAV.
2. At each month-end session, take the month-end adjusted closes of each ETF
   and compute the simple average of the last 12 month-end closes (the current
   one and the 11 before).
3. If an ETF's current month-end close is above its 12-month average, set its
   target weight to 1/7; otherwise set it to 0 (cash, earning nothing).
4. No shorting and no leverage. Weights are held until the next month-end.
   Expected to be out of each ETF roughly 30-40% of the time.

Implementation notes
* Month-end closes are the last close of each calendar month in the window,
  which is the last NYSE session of that month. The decision date's close is
  the last row, so it is the "current month-end close". (The engine's one
  forced initial decision, two sessions before OOS_START, is not a month-end;
  there the latest close stands in for it.)
* The first month in the window may be missing its early sessions, but its
  last close is still the true month-end close.
* lookback = 280 sessions (about 13 months) always contains at least 12
  month-ends. If fewer than 12 month-end closes are available for an ETF (or
  its price is missing), its slice stays in cash.
* Trades execute at the next session's close (engine convention).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_MONTHS = 12
SLICE = 1.0 / 7.0


class Strategy(BaseStrategy):
    universe = ["EWJ", "EWG", "EWU", "EWC", "EWA", "EWQ", "EWH"]
    rebalance = "M"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        out: dict[str, float] = {}
        for t in self.universe:
            closes = month_end[t].dropna()
            if len(closes) < SMA_MONTHS:
                out[t] = 0.0
                continue
            sma = float(closes.iloc[-SMA_MONTHS:].mean())
            close = float(prices[t].iloc[-1])
            if math.isnan(close) or math.isnan(sma):
                out[t] = 0.0
            else:
                out[t] = SLICE if close > sma else 0.0
        return out
