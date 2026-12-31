"""10-day moving-average timing of bond, commodity and currency futures.

Paper: Lutey, M. (2022), "Robust Testing for Bollinger Band, Moving Average and
Relative Strength Index", Journal of Finance Issues 20(1), 27-45.
doi:10.58886/jfi.v20i1.3218
The paper tests the rule on US stock portfolios. Applying it to these futures is
a transfer of the rule, not a replication of the paper's results.

Rules (meta.json "rules"):
1. Trade twelve futures (ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, LE=F,
   6E=F, 6J=F, 6A=F), each with its own fixed slice of 1/12 of NAV in notional
   exposure (our choice of markets and equal slices).
2. Every session, compute for each future the simple 10-day moving average of its
   back-adjusted closing prices: the current close and the nine sessions before it.
3. If the future's current close is strictly above its 10-day average, hold it
   long with a weight of +1/12.
4. Otherwise (close at or below the average) hold nothing in that market: its
   weight is 0, the slice is not moved to other markets, and there are no short
   positions. Each market is expected to be flat roughly half of the time.
5. The signal is re-evaluated daily from each day's close and sets the position
   for the following session (the engine executes at the next session's close).

Implementation notes
* Each market's average uses its own last 10 non-missing closes, including the
  decision date's. A market with fewer than 10 such closes, or with no close on
  the decision date, gets weight 0.
* The full target vector is returned every session, so held positions are also
  reset to their 1/12 slice as they drift (the simplest reading of "fixed slice").
* lookback = 30 sessions leaves room for gaps while still finding 10 closes.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MA_SESSIONS = 10
SLICE = 1.0 / 12.0


class Strategy(BaseStrategy):
    universe = [
        "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F", "HG=F",
        "ZC=F", "ZS=F", "LE=F", "6E=F", "6J=F", "6A=F",
    ]
    rebalance = "D"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target: dict[str, float] = {}
        for ticker in self.universe:
            series = prices[ticker]
            closes = series.dropna()
            is_long = False
            if len(closes) >= MA_SESSIONS and pd.notna(series.iloc[-1]):
                average = closes.iloc[-MA_SESSIONS:].mean()
                is_long = bool(closes.iloc[-1] > average)
            target[ticker] = SLICE if is_long else 0.0
        return target
