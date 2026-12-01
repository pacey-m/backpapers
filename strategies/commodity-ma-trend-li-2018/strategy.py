"""Moving-average trend following on commodity ETFs (proxy for Chinese futures).

Paper: Li, B., Zhang, D. and Zhou, Y. (2018), "Do trend following strategies
work in Chinese futures markets?", Journal of Futures Markets.
doi:10.1002/fut.21856

Rules (meta.json "rules"):
1. Universe: CPER, DBB, GLD, SLV, USO, UGA, UNG, CORN, WEAT, SOYB, CANE, DBA.
   Use daily adjusted closes.
2. On each trading day, compute each ETF's 10-session simple moving average
   (SMA10) and 50-session simple moving average (SMA50) of adjusted closes,
   both including today's close.
3. Signal: +1 (long) if SMA10 > SMA50, -1 (short) if SMA10 < SMA50, 0 if they
   are equal or if fewer than 50 valid closes are available.
4. Weight per ETF = signal / N, where N is the number of ETFs with at least 50
   valid closes on that date. Gross exposure is therefore at most 1 (100% of
   NAV), split equally.
5. ETFs without enough history get weight 0. Any capital not allocated earns
   the T-bill rate.
6. Rebalance daily to these target weights. Trades execute at the next
   session's close under the engine's convention.

Implementation notes
* Each ETF uses only its own non-NaN closes; the SMAs are the means of its last
  10 and last 50 valid closes.
* Because both averages must include today's close, an ETF whose close is
  missing on the decision date is treated as ineligible: weight 0 and not
  counted in N (simplest reading of "a ticker that is missing on a date gets
  weight 0").
* On the forced first decision date the signals are computed from the window
  as usual; nothing assumes a month-end or week-end.
* lookback = 80 sessions, comfortably more than the 50 closes needed.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FAST = 10
SLOW = 50


class Strategy(BaseStrategy):
    universe = [
        "CPER", "DBB", "GLD", "SLV", "USO", "UGA",
        "UNG", "CORN", "WEAT", "SOYB", "CANE", "DBA",
    ]
    rebalance = "D"
    lookback = 80

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        signals: dict[str, float] = {}
        for t in self.universe:
            if t not in prices.columns:
                continue
            col = prices[t]
            last = col.iloc[-1]
            if not np.isfinite(last):
                continue
            closes = col[np.isfinite(col.to_numpy(dtype=float))]
            if len(closes) < SLOW:
                continue
            sma_fast = float(closes.iloc[-FAST:].mean())
            sma_slow = float(closes.iloc[-SLOW:].mean())
            if sma_fast > sma_slow:
                signals[t] = 1.0
            elif sma_fast < sma_slow:
                signals[t] = -1.0
            else:
                signals[t] = 0.0

        n = len(signals)
        if n == 0:
            return {t: 0.0 for t in self.universe}
        return {t: float(signals.get(t, 0.0) / n) for t in self.universe}
