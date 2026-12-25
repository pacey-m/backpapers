"""Tactical trend following in VIX futures (via VIXY).

Paper: Jones, T. L. (2011), "A Look at the Use of VIX Futures in Investment
Portfolios: Buy-and-Hold versus Tactical Allocations", The Journal of Trading
6(2). doi:10.3905/jot.2011.6.2.022

Rules (meta.json "rules"):
1. Each day at the close, compute the 20-session simple moving average of VIXY's
   adjusted closing price, including the current close.
2. If VIXY's close is strictly above that average, the target is a long position
   of 20% of NAV in VIXY.
3. Otherwise the target is zero VIXY, and the whole portfolio is in cash.
4. Trade only when the state changes (from out to in, or from in to out). On all
   other days make no change, so the position is left to drift.
5. No short positions and no leverage. The capital not in VIXY stays in cash.
   The strategy is expected to be out of the market well over half of the time.

Implementation notes
* The state ("in" or "out") is read from the current VIXY holding in
  ctx.holdings. When it matches the signal, weights returns None (no trade).
* On the first decision nothing is held, so the strategy enters if the signal
  is on.
* With fewer than 20 closes available the signal is off (stay in cash).
* The last sentence of rule 5 describes expected behaviour and is not a
  condition to enforce.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "VIXY"
SMA_SESSIONS = 20
POSITION = 0.20


class Strategy(BaseStrategy):
    universe = ["VIXY"]
    rebalance = "D"
    lookback = 20

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[TICKER].dropna()
        signal_on = False
        if len(closes) >= SMA_SESSIONS:
            sma = float(closes.iloc[-SMA_SESSIONS:].mean())
            signal_on = float(closes.iloc[-1]) > sma

        held = ctx.holdings.get(TICKER, 0.0) > 0.0
        if signal_on == held:
            return None
        return {TICKER: POSITION if signal_on else 0.0}
