"""CSI 300 moving-average crossover trend (ASHR).

Paper: Xiao, L. (2026), "Qualitative Comparison of Trend Following and Mean
Reversion Strategy in CSI 300 Index under the View of Risk Adjusted Return in
Different Market State", Finance & Economics. doi:10.61173/fe11342

Rules (meta.json "rules"):
1. Each session close, compute the 20-day and 60-day simple moving averages of
   ASHR's adjusted close, both including the current close.
2. If SMA20 > SMA60, the target weight in ASHR is +1.0. Otherwise the target
   weight is 0 and the capital stays in cash. There is no shorting and no
   leverage.
3. Decisions are made daily on the close, and the engine executes at the next
   session's close.
4. No stop-losses or other filters. Fewer than 60 sessions of history means
   weight 0.
5. The strategy is expected to be out of the market roughly 35-45% of the time.

Implementation notes
* The target weight (1.0 or 0.0) is returned on every session. A 100% position
  in a single ETF does not drift away from 100%, so re-sending the same target
  causes no trading; only a crossover changes the position.
* "Fewer than 60 sessions of history" counts non-missing closes in the window
  passed in; with fewer than 60 the weight is 0.
* Rule 5 is a descriptive expectation, not a trading rule, so it is not coded.
* lookback = 70 sessions, enough for the 60-day average.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "ASHR"
FAST = 20
SLOW = 60


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 70

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].dropna()
        if len(close) < SLOW:
            return {TICKER: 0.0}
        sma_fast = float(close.iloc[-FAST:].mean())
        sma_slow = float(close.iloc[-SLOW:].mean())
        return {TICKER: 1.0 if sma_fast > sma_slow else 0.0}
