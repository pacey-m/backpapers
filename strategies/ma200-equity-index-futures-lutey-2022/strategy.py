"""200-day moving average timing on US equity index futures.

Paper: Lutey, M. (2022), "Robust Testing for Bollinger Band, Moving Average and
Relative Strength Index", Journal of Finance Issues. doi:10.58886/jfi.v20i1.3218

Rules (meta.json "rules"):
1. Universe: ES=F, NQ=F, RTY=F, YM=F (front contracts, back-adjusted prices).
   Decide once per session at the close; trades fill at the next session's close.
2. For each market, compute the 200-session simple moving average of its closes,
   including the current close. If fewer than 200 closes exist, the signal is off.
3. Signal is on if the current close is strictly above the 200-day average,
   otherwise off. Use only the comparison of close to average, never absolute
   price levels.
4. Target weight is +0.25 for each market whose signal is on and 0 for each
   market whose signal is off. No shorts, no leverage; gross exposure is at
   most 1.0.
5. Unallocated capital stays in cash and earns nothing. The strategy is expected
   to be fully flat in a given market roughly 25-30% of the time, and fully flat
   in all four during broad bear markets.

Implementation notes
* The close and its average come from the same back-adjusted series, so the
  comparison is a ratio test and the back-adjustment does not distort it.
* Rule 4 is read as a daily target: every session each market is set to exactly
  0.25 (signal on) or 0 (signal off). This resets small price drift each day
  (tiny trades), which keeps gross exposure at most 1.0 as rule 4 requires.
* A market with fewer than 200 valid (non-NaN) closes in the window, or a NaN
  current close, has its signal off.
* lookback = 210 sessions, enough for the 200-session average.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_WINDOW = 200
WEIGHT = 0.25


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "RTY=F", "YM=F"]
    rebalance = "D"
    lookback = 210

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            if t not in prices.columns:
                out[t] = 0.0
                continue
            window = prices[t].iloc[-SMA_WINDOW:]
            close = float(prices[t].iloc[-1])
            if len(window) < SMA_WINDOW or window.isna().any() or not math.isfinite(close):
                out[t] = 0.0
                continue
            sma = float(window.mean())
            out[t] = WEIGHT if close > sma else 0.0
        return out
