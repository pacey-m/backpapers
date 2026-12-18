"""Combination moving-average timing on multi-asset futures.

Paper: Glabadanidis, P. (2016), "Timing the Market with a Combination of
Moving Averages", International Review of Finance. doi:10.1111/irfi.12107

Rules (meta.json "rules"):
1. Universe: ES=F, NQ=F, RTY=F, ZN=F, ZB=F, GC=F, CL=F. Decide at every
   session close (daily).
2. For each market, take the back-adjusted daily closing price series.
3. For each window n in {5, 10, 20, 50, 100, 200} sessions, compute the simple
   moving average of the last n closes, including today's. The signal is 1 if
   today's close is above that average, otherwise 0.
4. Define f for each market as the average of its six signals, so f is one of
   0, 1/6, ..., 1.
5. Target weight of each market = f / 7 of NAV, long only. Maximum gross
   exposure is therefore 100%.
6. The unallocated remainder stays in cash and earns nothing. No shorts.
7. Expected to be fully out of an individual market only when its price is
   below all six averages. Overall exposure varies continuously.

Implementation notes
* A market needs at least 200 valid closes, with today's close present, before
  it is traded; otherwise (or with missing data) its weight is 0.
* "Above" is strict: a close equal to its average gives signal 0.
* Target weights are re-sent every session, as the rules set a daily target
  (so holdings are reset to f / 7 each day, drift included).
* Moving averages use the back-adjusted series as given by the engine.
* lookback = 260 sessions comfortably covers the 200-session window.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOWS = (5, 10, 20, 50, 100, 200)
N_MARKETS = 7


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "RTY=F", "ZN=F", "ZB=F", "GC=F", "CL=F"]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        longest = max(WINDOWS)
        for t in self.universe:
            if t not in prices.columns:
                out[t] = 0.0
                continue
            col = prices[t]
            last = col.iloc[-1]
            series = col.dropna()
            if pd.isna(last) or len(series) < longest:
                out[t] = 0.0
                continue
            close = float(series.iloc[-1])
            above = 0
            for n in WINDOWS:
                sma = float(series.iloc[-n:].mean())
                if math.isfinite(sma) and close > sma:
                    above += 1
            f = above / len(WINDOWS)
            out[t] = float(f / N_MARKETS)
        return out
