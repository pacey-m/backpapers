"""Green stocks to green bonds safe-haven rotation.

Paper: Tiwari, A. K., Abakah, E. J. A., Yaya, O. S. and Appiah, K. O. (2022),
"Tail risk dependence, co-movement and predictability between green bond and
green stocks", Applied Economics. doi:10.1080/00036846.2022.2085869

Rules (meta.json "rules"):
1. Universe: ICLN (green stocks, signal and traded) and GRNB (green bonds,
   traded).
2. At each weekly rebalance (last session of the week), compute the 50-session
   simple moving average of ICLN's adjusted close, including the current day.
3. If ICLN's close is above its 50-day SMA, set the target weights to ICLN 100%
   and GRNB 0%.
4. Otherwise (ICLN at or below its SMA), set the target weights to GRNB 100%
   and ICLN 0%.
5. No shorting and no leverage. The strategy is expected to be out of ICLN
   roughly 35-45% of the time.
6. Trades execute at the next session's close under the engine's standard costs.

Implementation notes
* The SMA is the mean of the last 50 adjusted closes of ICLN, the decision
  date's close included.
* If fewer than 50 valid ICLN closes are available (or the latest close is
  missing), hold no position (all cash), as noted in the extraction step.
* The target weights are returned at every weekly decision; the engine trades
  only the difference from the drifted holdings.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "ICLN"
HAVEN = "GRNB"
SMA_SESSIONS = 50


class Strategy(BaseStrategy):
    universe = ["ICLN", "GRNB"]
    rebalance = "W"
    lookback = 60

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[SIGNAL].iloc[-SMA_SESSIONS:]
        if len(closes) < SMA_SESSIONS or closes.isna().any():
            return {SIGNAL: 0.0, HAVEN: 0.0}
        close = float(closes.iloc[-1])
        sma = float(closes.mean())
        if close > sma:
            return {SIGNAL: 1.0, HAVEN: 0.0}
        return {SIGNAL: 0.0, HAVEN: 1.0}
