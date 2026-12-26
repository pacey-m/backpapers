"""VIX-timed value versus growth rotation.

Paper: Boscaljon, B., Filbeck, G. and Zhao, X. J. (2011), "Market timing using
the VIX for style rotation", Financial Services Review 20(1).
doi:10.61190/fsr.v20i1.4689

Rules (meta.json "rules"):
1. Decide every session using daily closes. On each session t, compute the VIX
   signal s_t = VIX close on t divided by the simple average of the VIX closes
   over the last 75 sessions (including t), minus 1.
2. A session is a 'value signal' if s_t >= +0.10, and a 'growth signal' if
   s_t <= -0.10. Otherwise it gives no signal.
3. The target direction on session t comes from the most recent signal among the
   last 30 sessions (t-29 through t, including t). A newer signal therefore
   restarts the 30-session holding period, and an opposite signal reverses the
   position at once.
4. If the most recent signal is a value signal: weight +1.0 in IVE and -1.0 in
   IVW.
5. If the most recent signal is a growth signal: weight +1.0 in IVW and -1.0 in
   IVE.
6. If there was no signal in the last 30 sessions: weight 0 in both ETFs (all
   cash).
7. Trade only when the target direction (value, growth or flat) differs from the
   direction of the previous session; otherwise return no change. ^VIX always
   has weight 0.

Implementation notes
* The strategy is stateless: the previous session's direction is recomputed
  from the 30 sessions ending at t-1.
* Missing VIX closes are forward-filled. A signal needs a full 75 VIX
  observations.
* A signal exactly at the threshold counts; a tiny tolerance absorbs
  floating-point rounding.
* If the target is not flat but neither ETF is held (the first decision of the
  backtest), the target is set even though the direction has not changed.
* lookback = 110 sessions covers the 31 signal sessions (t-30 through t), each
  with its 75-session average (105 rows).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

AVERAGE_WINDOW = 75
THRESHOLD = 0.10
HOLD_SESSIONS = 30
TOLERANCE = 1e-12

VALUE = 1
GROWTH = -1
FLAT = 0


def _direction(signals: np.ndarray) -> int:
    """The most recent non-zero signal in the window, or FLAT if there is none."""
    fired = signals[signals != FLAT]
    return int(fired[-1]) if fired.size else FLAT


class Strategy(BaseStrategy):
    universe = ["IVE", "IVW", "^VIX"]
    rebalance = "D"
    lookback = 110

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        vix = prices["^VIX"].ffill()
        average = vix.rolling(AVERAGE_WINDOW, min_periods=AVERAGE_WINDOW).mean()
        deviation = (vix / average - 1.0).to_numpy()
        signals = np.where(
            deviation >= THRESHOLD - TOLERANCE,
            VALUE,
            np.where(deviation <= -THRESHOLD + TOLERANCE, GROWTH, FLAT),
        )

        target = _direction(signals[-HOLD_SESSIONS:])
        previous = _direction(signals[-HOLD_SESSIONS - 1:-1])

        held = "IVE" in ctx.holdings or "IVW" in ctx.holdings
        not_yet_invested = target != FLAT and not held
        if target == previous and not not_yet_invested:
            return None

        return {"IVE": float(target), "IVW": float(-target), "^VIX": 0.0}
