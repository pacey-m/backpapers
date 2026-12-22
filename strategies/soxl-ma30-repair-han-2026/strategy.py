"""SOXL daily MA30 repair-and-hold trend rule.

Paper: Han, Y. (韩英善) (2026), "FHAT Technical Note 094: SOXL Dec 21: Breakout
or Pullback at Resistance?", Zenodo. doi:10.5281/zenodo.25455840

Rules (meta.json "rules"):
1. Each session close, compute the 30-session simple moving average (MA30) of
   SOXL daily adjusted closes, including the current close.
2. Entry: if flat and SOXL has closed above its own MA30 on each of the last 3
   sessions (including today), set the target weight to +1.0 (long, 100% of NAV).
3. Hold: while long, return no change as long as the close stays at or above MA30.
4. Exit: if the close is below MA30, set the weight to 0 (cash). Cash earns nothing.
5. No shorting. Expect to be in cash roughly 35-45% of the time.
6. Decisions are made on the daily close and execute at the next session's
   close, per the engine.

Implementation notes
* The current position is read from ctx.holdings (long if SOXL weight > 0).
* "Above" is strict (close > MA30) for entry; exit is strict (close < MA30), so
  a close exactly at MA30 keeps a long position and does not open a new one.
* While flat and no entry fires, or while long and no exit fires, the strategy
  returns None (no trade); the long position drifts with its price.
* Three MA30 values need 32 closes. With fewer valid closes (or NaN values)
  the strategy takes no new position; if long, it keeps the position unchanged.
* Signals use daily closes only (close-based exit, no intraday stop).
* lookback = 40 sessions comfortably covers the 32 closes needed.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SOXL"
MA_WINDOW = 30
CONFIRM_SESSIONS = 3
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 40

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        close = prices[TICKER].dropna()
        if len(close) < MA_WINDOW + CONFIRM_SESSIONS - 1:
            return None  # insufficient history: stay as is (flat at start)

        ma = close.rolling(MA_WINDOW).mean()
        last_close = close.iloc[-CONFIRM_SESSIONS:]
        last_ma = ma.iloc[-CONFIRM_SESSIONS:]
        if any(math.isnan(float(v)) for v in last_ma):
            return None

        is_long = ctx.holdings.get(TICKER, 0.0) > 0.0

        if is_long:
            if float(last_close.iloc[-1]) < float(last_ma.iloc[-1]):
                return {TICKER: 0.0}
            return None

        if bool((last_close > last_ma).all()):
            return {TICKER: LONG_WEIGHT}
        return None
