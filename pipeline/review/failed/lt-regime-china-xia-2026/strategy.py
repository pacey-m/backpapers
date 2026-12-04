"""Lunde-Timmermann bull/bear regime switching on China A-shares.

Paper: Xia, Y. (2026), "Systematic identification of bear and bull markets for
trading strategy design", Journal of Fintech and Business Analysis 3(4), 94-113.
doi:10.54254/3049-5768/2026.39743

Rules (meta.json "rules"):
1. Signal series: daily closes of the SSE Composite Index (000001.SS),
   forward-filled onto NYSE sessions with the last available Chinese close.
   Thresholds are fixed: bull-entry threshold lambda1 = 0.20 and bear-entry
   threshold lambda2 = 0.25.
2. On each daily decision, run the Lunde-Timmermann filter over the whole
   available history window, oldest to newest. Start in the bull state, with
   the running peak equal to the first valid index close.
3. In the bull state on each session: first update running peak =
   max(running peak, today's close). If today's close < (1 - 0.25) x running
   peak, switch to the bear state and set running trough = today's close.
4. In the bear state on each session: first update running trough =
   min(running trough, today's close). If today's close > (1 + 0.20) x running
   trough, switch to the bull state and set running peak = today's close.
5. The state reached on the decision date is the regime. Bull regime: target
   weight 1.0 (100% of NAV) in ASHR. Bear regime: weight 0 in ASHR and the
   whole portfolio in cash, which earns nothing.
6. 000001.SS is signal-only and always has weight 0. There is no leverage and
   no short position.

Implementation notes
* The index column is forward-filled within the window and leading NaNs are
  dropped before the filter runs. If no valid index close exists, ASHR gets 0.
* The filter is path-dependent, so it runs as a plain loop over the whole
  window (lookback = 700 sessions) on every call; it restarts in the bull state
  at the first valid close of the window (a documented deviation).
* The full target weights are returned every day, as the extraction notes ask;
  with a single 100% position or all cash, trades only occur on regime switches.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = "ASHR"
SIGNAL = "000001.SS"
BULL_THRESHOLD = 0.20   # lambda1: rise from trough that starts a bull phase
BEAR_THRESHOLD = 0.25   # lambda2: fall from peak that starts a bear phase
BULL_WEIGHT = 1.0


def _is_bull(closes: list[float]) -> bool:
    """Run the Lunde-Timmermann filter and return True if the final state is bull."""
    bull = True
    peak = closes[0]
    trough = closes[0]
    for close in closes:
        if bull:
            peak = max(peak, close)
            if close < (1.0 - BEAR_THRESHOLD) * peak:
                bull = False
                trough = close
        else:
            trough = min(trough, close)
            if close > (1.0 + BULL_THRESHOLD) * trough:
                bull = True
                peak = close
    return bull


class Strategy(BaseStrategy):
    universe = ["ASHR", "000001.SS"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        signal = prices[SIGNAL].ffill().dropna()
        closes = [float(x) for x in signal.to_numpy()]
        closes = [x for x in closes if math.isfinite(x) and x > 0.0]
        if not closes:
            return {TRADED: 0.0, SIGNAL: 0.0}
        weight = BULL_WEIGHT if _is_bull(closes) else 0.0
        return {TRADED: weight, SIGNAL: 0.0}
