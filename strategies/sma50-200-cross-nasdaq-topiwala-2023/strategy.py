"""50/200-day SMA crossover timing on the Nasdaq (long/short).

Paper: Topiwala, P. (2023), "Surviving Black Swans II: Timing the 2020-2022
Roller Coaster", Journal of Risk and Financial Management 16(2), 106.
doi:10.3390/jrfm16020106

Rules (meta.json "rules"):
1. Decide each day at the close (daily rebalance) using QQQ adjusted closes.
2. Compute SMA50 as the simple average of the last 50 closes and SMA200 as the
   simple average of the last 200 closes, both including today's close.
3. If SMA50 > SMA200, set the QQQ target weight to +1.0 (fully long, no leverage).
4. Otherwise (SMA50 <= SMA200), set the QQQ target weight to -1.0 (fully short).
5. Hold the position until the signal flips. Trades execute at the next close
   under the engine's standard cost.
6. Before 200 closes exist, hold no position. Expected to be short roughly
   20-30% of the time.

Implementation notes
* Entry/exit style: the current side is read from ctx.holdings. When the held
  side already matches the signal, the strategy returns None, so the position
  is kept as it is (drifting with the price) and not rebalanced every day.
  A trade is sent only when the signal flips or when nothing is held yet.
* "Before 200 closes exist" is read as fewer than 200 non-missing closes in the
  window; then the target is flat ({}).
* lookback = 210 sessions, enough for the 200-day average.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "QQQ"
FAST = 50
SLOW = 200


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 210

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        close = prices[TICKER].dropna()
        held = float(ctx.holdings.get(TICKER, 0.0))

        if len(close) < SLOW:
            return None if held == 0.0 else {TICKER: 0.0}

        sma_fast = float(close.iloc[-FAST:].mean())
        sma_slow = float(close.iloc[-SLOW:].mean())
        target = 1.0 if sma_fast > sma_slow else -1.0

        if (held > 0.0 and target > 0.0) or (held < 0.0 and target < 0.0):
            return None
        return {TICKER: target}
