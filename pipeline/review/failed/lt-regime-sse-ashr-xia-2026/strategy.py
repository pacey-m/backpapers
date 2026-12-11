"""Lunde-Timmermann bull/bear switch on Chinese A-shares.

Paper: Xia, Y. (2026), "Systematic identification of bear and bull markets for
trading strategy design", Journal of Fintech and Business Analysis 3(4).
doi:10.54254/3049-5768/2026.39743

Rules (meta.json "rules"):
1. Signal series: daily closes of the Shanghai Composite (000001.SS). Align them
   to the engine's NYSE sessions by forward-filling the last available index
   close; drop missing values before the first valid close. Parameters:
   bull-entry threshold lambda1 = 0.20, bear-entry threshold lambda2 = 0.25.
2. On each daily decision date, run the Lunde-Timmermann recursion forward over
   the whole available history window (about 700 sessions), using index closes
   up to and including the decision date.
3. Start of the recursion: the state is 'undetermined', and both the running
   peak and the running trough are set to the first close.
4. Undetermined state: on each later day, update the running peak =
   max(peak, close) and the running trough = min(trough, close). If the close
   is below peak*(1-0.25), switch to bear, with the running trough set to that
   close. Otherwise, if the close is above trough*(1+0.20), switch to bull,
   with the running peak set to that close.
5. Bull state: update the running peak = max(peak, close). If the close falls
   below peak*(1-0.25), switch to bear and set the running trough to that close.
6. Bear state: update the running trough = min(trough, close). If the close
   rises above trough*(1+0.20), switch to bull and set the running peak to that
   close.
7. Allocation: if the state on the decision date is bull, the target weight of
   ASHR is 1.0 (100% of NAV). If the state is bear or undetermined, ASHR weight
   is 0 and the whole portfolio is in cash, which earns nothing. 000001.SS
   always has weight 0.
8. Return 'no change' when the target equals the current position. Trades
   execute at the next session's close, as the engine does.

Implementation notes
* The recursion restarts from the first valid close of the 700-session window
  at every decision (stateless, deterministic).
* With fewer than 2 valid index closes the state is treated as undetermined
  (ASHR target 0).
* "Target equals the current position" is read as: target 1.0 and ASHR is
  already held long (any positive weight, since holdings drift), or target 0
  and ASHR is not held. Otherwise the target is sent.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "000001.SS"
ASSET = "ASHR"
LAMBDA_BULL = 0.20
LAMBDA_BEAR = 0.25
BULL_WEIGHT = 1.0

UNDETERMINED, BULL, BEAR = 0, 1, -1


def _lt_state(closes: np.ndarray) -> int:
    """Run the Lunde-Timmermann recursion and return the final state."""
    state = UNDETERMINED
    peak = trough = float(closes[0])
    for c in closes[1:]:
        close = float(c)
        if state == UNDETERMINED:
            peak = max(peak, close)
            trough = min(trough, close)
            if close < peak * (1.0 - LAMBDA_BEAR):
                state, trough = BEAR, close
            elif close > trough * (1.0 + LAMBDA_BULL):
                state, peak = BULL, close
        elif state == BULL:
            peak = max(peak, close)
            if close < peak * (1.0 - LAMBDA_BEAR):
                state, trough = BEAR, close
        else:
            trough = min(trough, close)
            if close > trough * (1.0 + LAMBDA_BULL):
                state, peak = BULL, close
    return state


class Strategy(BaseStrategy):
    universe = ["ASHR", "000001.SS"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        index = prices[SIGNAL].ffill().dropna()
        closes = index.to_numpy(dtype=float)
        if len(closes) < 2:
            state = UNDETERMINED
        else:
            state = _lt_state(closes)

        target = BULL_WEIGHT if state == BULL else 0.0
        held = float(ctx.holdings.get(ASSET, 0.0)) > 0.0
        if (target > 0.0) == held:
            return None
        return {ASSET: target, SIGNAL: 0.0}
