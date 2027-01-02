"""5/20-day moving average crossover on US, China, Hong Kong and European equities.

Paper: Miao, X. (2026), "Accessibility-Driven Consensus in Trading Signals: A
Strict Intersection Approach from Global Financial Apps", Modern Economics &
Management Forum 7(6). doi:10.32629/memf.v7i6.5722

Rules (meta.json "rules"):
1. Trade four ETFs, one per market studied: SPY (United States), ASHR (Mainland
   China), EWH (Hong Kong) and VGK (Europe). Each has its own slice of 25% of
   NAV (equal slices are our choice).
2. At every daily close, compute for each ETF the simple moving average of the
   last 5 daily closes and of the last 20 daily closes, both including the
   current close.
3. Enter a long position of 25% in an ETF when its 5-day average crosses above
   its 20-day average.
4. Exit that ETF to cash when its 5-day average crosses below its 20-day
   average. There are no short positions, stops or other filters. So each ETF is
   held while the last cross was upward, which is expected to leave a slice out
   of the market roughly 40% of the time.

Implementation notes
* An ETF's state is set by the most recent day in the window on which the two
  averages differed: long if SMA5 > SMA20, flat if SMA5 < SMA20. Equal averages
  therefore keep the previous state. On the first decision this opens every ETF
  whose last cross was upward.
* A trade is sent only when that state differs from ctx.holdings. Each ETF is
  traded on its own: the others are kept (None) and not rebalanced to 25%. If no
  state changes, the method returns None.
* Averages within a relative 1e-12 of each other count as equal, to absorb
  floating-point noise.
* lookback = 40 sessions gives 21 daily comparisons of the two averages.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FAST_DAYS = 5
SLOW_DAYS = 20
SLICE = 0.25
TIE_TOL = 1e-12


class Strategy(BaseStrategy):
    universe = ["SPY", "ASHR", "EWH", "VGK"]
    rebalance = "D"
    lookback = 40

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        fast = prices.rolling(FAST_DAYS).mean()
        slow = prices.rolling(SLOW_DAYS).mean()
        gap = fast - slow

        target: dict[str, float | None] = {}
        changed = False
        for ticker in self.universe:
            target[ticker] = None
            # Rows without a full slow average are NaN and drop out here too.
            decided = gap[ticker][gap[ticker].abs() > TIE_TOL * slow[ticker]]
            if decided.empty:
                continue
            is_long = bool(decided.iloc[-1] > 0.0)
            is_held = ctx.holdings.get(ticker, 0.0) > 0.0
            if is_long != is_held:
                target[ticker] = SLICE if is_long else 0.0
                changed = True

        return target if changed else None
