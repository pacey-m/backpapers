"""VIX-conditioned investing-vs-funding currency spread.

Paper: Smales, L. A. and Kininmonth, J. N. (2016), "FX Market Returns and Their
Relationship to Investor Fear", International Review of Finance.
doi:10.1111/irfi.12083

Rules (meta.json "rules"):
1. Each session close, compute the 10-session simple moving average of ^VIX
   closes (including today's close).
2. If today's ^VIX close is below its 10-session average (calm regime): target
   weights FXA +0.5, FXY -0.5.
3. Otherwise (fear regime, VIX at or above its average): target weights
   FXA -0.5, FXY +0.5.
4. ^VIX weight is always 0. Gross exposure is 1.0. Rebalance daily; trades
   execute at the next session's close.
5. If fewer than 10 VIX observations are available, hold no position.

Implementation notes
* "Rebalance daily" is read literally: the target weights (+/-0.5) are returned
  on every session, so positions are reset to exactly 0.5 each day and any drift
  since the previous session is traded back.
* ^VIX is a signal only; it always gets weight 0.
* NaN VIX closes are dropped before counting observations; with fewer than 10
  valid closes (or a missing close today) the strategy holds nothing.
* lookback = 20 sessions, which comfortably contains the 10 closes needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_WINDOW = 10
LEG = 0.5
VIX = "^VIX"


class Strategy(BaseStrategy):
    universe = ["FXA", "FXY", "^VIX"]
    rebalance = "D"
    lookback = 20

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {"FXA": 0.0, "FXY": 0.0, VIX: 0.0}
        vix_raw = prices[VIX]
        if pd.isna(vix_raw.iloc[-1]):
            return flat
        vix = vix_raw.dropna()
        if len(vix) < SMA_WINDOW:
            return flat
        sma = float(vix.iloc[-SMA_WINDOW:].mean())
        today = float(vix.iloc[-1])
        if today < sma:
            return {"FXA": LEG, "FXY": -LEG, VIX: 0.0}
        return {"FXA": -LEG, "FXY": LEG, VIX: 0.0}
