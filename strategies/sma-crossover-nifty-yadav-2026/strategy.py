"""10/75-day moving average crossover on Indian equities (INDA).

Paper: Yadav, A. and Shewale, B. (2026), "Do Simple Trading Rules Survive Out
of Sample? Evidence On Backtest Overfitting and Trading Costs from Indian
Equity Indices, With Lessons for No-Code Backtesting Platforms", Iconic
Research and Engineering Journals 10(5), 6636-6651. doi:10.64388/ire1725814

Rules (meta.json "rules"):
1. Each session, compute the 10-session simple moving average and the
   75-session simple moving average of INDA's adjusted daily closes, both
   including the current close.
2. If the 10-session average is strictly above the 75-session average, the
   target weight in INDA is 100% of NAV.
3. Otherwise, the target weight in INDA is 0%, and the capital stays in cash,
   which earns nothing.
4. The decision is made at each session's close and executed by the engine at
   the next session's close. No leverage and no short positions are used.
5. Before 75 sessions of history are available, hold cash.

Implementation notes
* The target (1.0 or 0.0) is returned every session. With a single asset held
  at 100% of NAV and no cash, the weight does not drift, so re-sending the same
  target trades nothing; only a crossover produces a trade.
* Fewer than 75 valid closes, or a non-finite average, means weight 0 (cash).
* lookback = 100 sessions, comfortably more than the 75 needed.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "INDA"
FAST = 10
SLOW = 75


class Strategy(BaseStrategy):
    universe = ["INDA"]
    rebalance = "D"
    lookback = 100

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].dropna()
        if len(close) < SLOW:
            return {TICKER: 0.0}
        fast = float(close.iloc[-FAST:].mean())
        slow = float(close.iloc[-SLOW:].mean())
        if not (math.isfinite(fast) and math.isfinite(slow)):
            return {TICKER: 0.0}
        return {TICKER: 1.0 if fast > slow else 0.0}
