"""Filter-rule timing of the REIT market.

Paper: Muhlhofer, T. (2017), "They Would If They Could: Assessing the
Bindingness of the Property Holding Constraints for REITs", Real Estate
Economics. doi:10.1111/1540-6229.12141

Rules (meta.json "rules"):
1. State is either LONG or CASH. The initial state at the first decision date
   is CASH, and the running trough is set to the first close.
2. Each session, in CASH state: update the running trough (the lowest close
   since the last switch to CASH). If the close is at least 10% above the
   trough, switch to LONG and set the running peak to the current close.
3. In LONG state: update the running peak (the highest close since the last
   switch to LONG). If the close is at least 10% below the peak, switch to
   CASH and set the running trough to the current close.
4. Target weight in VNQ is 1.0 when LONG and 0 when CASH. Return the previous
   weight (no change) otherwise. Cash earns nothing.
5. Use about 700 sessions of history to initialise the state by replaying the
   filter from the start of the window. The strategy is expected to be in cash
   roughly a third of the time or more.

Implementation notes
* The strategy keeps no state between calls. On every decision date the filter
  is replayed over the whole window (lookback = 700 sessions), starting in CASH
  with the trough at the window's first close; the state after the last close
  (the decision date) is the current state.
* "At least 10%" is read as close >= 1.10 * trough (enter) and
  close <= 0.90 * peak (exit).
* The replayed state is compared with the position actually held
  (ctx.holdings): if LONG and VNQ is not held, buy to 1.0; if CASH and VNQ is
  held, sell to 0. Otherwise return None, so the position is left to drift and
  is not rebalanced daily. Comparing with holdings (rather than only acting on
  the day of a switch) also invests at the first decision when the replayed
  state is already LONG, and keeps the position consistent if the rolling
  window ever changes the replayed state.
* Signals use daily closes only.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "VNQ"
FILTER = 0.10
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["VNQ"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[TICKER].dropna().to_numpy(dtype=float)
        if len(closes) == 0:
            return None

        is_long = False
        trough = closes[0]
        peak = closes[0]
        for c in closes[1:]:
            if is_long:
                peak = max(peak, c)
                if c <= peak * (1.0 - FILTER):
                    is_long = False
                    trough = c
            else:
                trough = min(trough, c)
                if c >= trough * (1.0 + FILTER):
                    is_long = True
                    peak = c

        held = ctx.holdings.get(TICKER, 0.0) != 0.0
        if is_long and not held:
            return {TICKER: LONG_WEIGHT}
        if not is_long and held:
            return {TICKER: 0.0}
        return None
