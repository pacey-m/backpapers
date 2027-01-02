"""Dow volume momentum oscillator with a 50-day holding period.

Paper: Hsu, P.-H. and Kuan, C.-M. (2005), "Re-Examining the Profitability of
Technical Analysis with White's Reality Check", Journal of Financial
Econometrics 3(4), 606-628.

Rules (meta.json "rules"):
1. Trade DIA only. The signal uses the daily share volume q of the Dow Jones
   Industrial Average (^DJI, never traded, weight always 0). Decide every
   session after the close using all history available; the order is filled at
   the next session's close.
2. Each session t, compute the 250-session rate of change of volume:
   ROC_t = (q_t - q_{t-250}) / q_{t-250}. A missing or zero volume is replaced
   by the last valid volume (our choice).
3. The oscillator O_t is the simple 5-session moving average of ROC (ROC_t and
   the four before it).
4. Long signal: O crosses the +20% overbought level from below, meaning
   O_{t-1} <= 0.20 and O_t > 0.20. It opens a position of +100% of NAV in DIA.
5. Short signal: O crosses the -20% oversold level from above, meaning
   O_{t-1} >= -0.20 and O_t < -0.20. It opens a position of -100% of NAV in DIA.
6. A position opened by a signal on session t is the target on sessions t
   through t+49 (50 sessions) and is then closed. All signals during this time,
   in either direction, are ignored (our choice). A crossing on session t+50 or
   later can open a new position (our choice).
7. Whenever no position is open, the target weight is 0 (cash). Positions are
   the full +1, 0 or -1 with no scaling, stop or filter.

Implementation notes
* The position is rebuilt on every call by walking forward, from a flat start,
  through all sessions up to the decision date (expanding = True). The holding
  period is counted from the signal session, not from the fill.
* The DIA target is returned every session, so the position is held at the full
  +1 or -1 (a short is rebalanced back to -100% as the price moves).
* A crossing needs both O_{t-1} and O_t, so the first possible signal needs 256
  sessions of volume.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = "DIA"
SIGNAL = "^DJI"
ROC_LAG = 250
SMOOTH = 5
LEVEL = 0.20
HOLD = 50


class Strategy(BaseStrategy):
    universe = ["DIA", "^DJI"]
    rebalance = "D"
    lookback = 256
    expanding = True
    fields = ["volume"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        volume = ctx.bars["volume"][SIGNAL]
        q = volume.where(volume > 0).ffill()
        roc = (q - q.shift(ROC_LAG)) / q.shift(ROC_LAG)
        osc = roc.rolling(SMOOTH).mean()
        previous = osc.shift(1)

        # Comparisons with NaN are False, so a crossing needs both values.
        up = ((previous <= LEVEL) & (osc > LEVEL)).to_numpy()
        down = ((previous >= -LEVEL) & (osc < -LEVEL)).to_numpy()

        entry: int | None = None
        side = 0.0
        for i in np.flatnonzero(up | down):
            if entry is None or i - entry >= HOLD:
                entry = int(i)
                side = 1.0 if up[i] else -1.0

        active = entry is not None and len(osc) - 1 - entry < HOLD
        return {TRADED: side if active else 0.0, SIGNAL: 0.0}
