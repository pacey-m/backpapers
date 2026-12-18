"""Combination moving average timing on crypto pairs.

Paper: Glabadanidis, P. (2016), "Timing the Market with a Combination of
Moving Averages", International Review of Finance. doi:10.1111/irfi.12107

Rules (meta.json "rules"):
1. Universe: BTC-USD, ETH-USD, LTC-USD. Each coin has a capital slice of 1/3
   of NAV.
2. Each UTC-day close, for each coin and each window L in {3, 5, 10, 20, 40}
   days, compute the simple moving average of the last L daily closes,
   including today's.
3. Set the signal to 1 if today's close is above the L-day SMA, otherwise 0.
4. For each coin, let f be the average of the five signals (0, 0.2, 0.4, 0.6,
   0.8 or 1).
5. The target weight of each coin is f/3. All weights are long-only.
6. The remaining capital, 1 - sum of weights, stays in cash earning nothing.
7. Rebalance daily. Orders fill at the next session's close.
8. Expected to be out of each coin, or partly out, a large share of the time.
   Gross exposure is at most 100%.

Implementation notes
* "Above" is strict: a close equal to its SMA gives signal 0.
* A coin with fewer than 40 valid closes in the window (the longest SMA cannot
  be computed) gets weight 0. The engine normally guarantees full history, so
  this is only a safeguard.
* Target weights are returned every day (daily rebalance to f/3), as the
  rules specify; the engine trades only the differences.
* lookback = 45 days, enough for the 40-day SMA and within the ~50-day limit
  for coins listed in late 2017.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOWS = (3, 5, 10, 20, 40)
SLICE = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "LTC-USD"]
    rebalance = "D"
    lookback = 45

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        longest = max(WINDOWS)
        for t in self.universe:
            closes = prices[t].dropna()
            if len(closes) < longest:
                out[t] = 0.0
                continue
            close = float(closes.iloc[-1])
            signals = [
                1.0 if close > float(closes.iloc[-w:].mean()) else 0.0
                for w in WINDOWS
            ]
            f = sum(signals) / len(WINDOWS)
            out[t] = float(f * SLICE)
        return out
