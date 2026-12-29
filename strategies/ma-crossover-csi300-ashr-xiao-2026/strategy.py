"""CSI 300 moving-average crossover trend following (ASHR).

Paper: 肖丽恒 (2026), "Qualitative Comparison of Trend Following and Mean
Reversion Strategy in CSI 300 Index under the View of Risk Adjusted Return in
Different Market State", Finance & Economics. doi:10.61173/fe11342

Rules (meta.json "rules"):
1. Trade a single instrument, ASHR, as the investable stand-in for the CSI 300
   Index. Evaluate the signal at every daily close.
2. On each decision date, compute two simple (equally weighted) moving averages
   of ASHR's daily closes, both including the current close: a fast one over
   the last 20 sessions and a slow one over the last 60 sessions (both lengths
   are our choice).
3. If the fast average is strictly above the slow average, set the ASHR target
   weight to 1.0 (100% of NAV, long).
4. Otherwise, including when the two averages are equal or fewer than 60 closes
   are available, set the ASHR weight to 0 and hold cash. There are no short
   positions, stops or other filters. The rule is expected to be out of the
   market roughly half of the time.

Implementation notes
* The full target (1.0 or 0.0) is returned on every session.
* Missing closes are dropped before averaging. With fewer than 60 valid closes
  in the window, the weight is 0.
* lookback = 60 sessions, exactly the length of the slow average.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "ASHR"
FAST_WINDOW = 20
SLOW_WINDOW = 60


class Strategy(BaseStrategy):
    universe = ["ASHR"]
    rebalance = "D"
    lookback = SLOW_WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[TICKER].dropna()
        if len(closes) < SLOW_WINDOW:
            return {TICKER: 0.0}
        fast = float(closes.iloc[-FAST_WINDOW:].mean())
        slow = float(closes.iloc[-SLOW_WINDOW:].mean())
        return {TICKER: 1.0 if fast > slow else 0.0}
