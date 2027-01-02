"""Bull and bear regime switching in Chinese A-shares (20% Lunde-Timmermann filter).

Paper: Xia, Y. (2026), "Systematic identification of bear and bull markets for
trading strategy design", Journal of Fintech and Business Analysis 3(4).
doi:10.54254/3049-5768/2026.39743

Rules (meta.json "rules"):
1. The signal is the daily close of the Shanghai Composite Index (000001.SS). It
   is never traded. The regime is rebuilt from all its closes from the start of
   2015 up to the decision date, skipping days without a quote.
2. Start in the bull state at the first available close, with that close as the
   running peak (our choice).
3. In the bull state, keep the running peak as the highest close since the bull
   phase began. When a close is below 0.80 times that peak (a 20% bear
   threshold), switch to the bear state and restart the running trough at that
   close (the restart is our choice).
4. In the bear state, keep the running trough as the lowest close since the bear
   phase began. When a close is above 1.20 times that trough (a 20% bull
   threshold), switch to the bull state and restart the running peak at that
   close (the restart is our choice).
5. In the bull state hold 100% of NAV in ASHR. In the bear state hold nothing
   (all cash). There is no short position and no leverage.
6. The state is checked every session, and the allocation changes only after a
   switch has been confirmed by a close. The trade is made at the next
   session's close.

Implementation notes
* ``expanding = True``: ``prices`` holds every session since the history begins,
  so the state machine is run in one pass over all signal closes on each call.
* The running peak or trough includes the current close before the threshold is
  tested. Both thresholds are strict inequalities.
* The signal is read on NYSE sessions. Repeated (forward-filled) index values do
  not change the state.
* A trade is sent only when the position does not match the state (read from
  ``ctx.holdings``); otherwise ``None`` is returned and nothing is traded.
* 000001.SS is in the universe only as a signal and never gets a weight.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "000001.SS"
TRADED = "ASHR"
SIGNAL_START = "2015-01-01"
BEAR_LEVEL = 0.80   # bear when close < 0.80 * running peak
BULL_LEVEL = 1.20   # bull when close > 1.20 * running trough


def _is_bull(closes: list[float]) -> bool:
    """Run the regime filter from the first close (bull) to the last one."""
    bull = True
    extreme = closes[0]  # running peak in a bull phase, running trough in a bear phase
    for close in closes[1:]:
        if bull:
            extreme = max(extreme, close)
            if close < BEAR_LEVEL * extreme:
                bull = False
                extreme = close
        else:
            extreme = min(extreme, close)
            if close > BULL_LEVEL * extreme:
                bull = True
                extreme = close
    return bull


class Strategy(BaseStrategy):
    universe = ["ASHR", "000001.SS"]
    rebalance = "D"
    lookback = 260
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[SIGNAL].loc[SIGNAL_START:].dropna().tolist()
        if not closes:
            return None

        bull = _is_bull(closes)
        held = TRADED in ctx.holdings
        if bull and not held:
            return {TRADED: 1.0}
        if not bull and held:
            return {TRADED: 0.0}
        return None
