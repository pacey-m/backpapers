"""Daily growth-value reversal with a no-trade band (Russell 1000 style ETFs).

Paper: Salotra, G. and Pinsky, E. (2026), "Inertia or Reversal? Cost-Aware
Optimization of Growth-Value Rotation with Exchange-Traded Funds", Risks.
doi:10.3390/risks14110262

Rules (meta.json "rules"):
1. Universe: IWF (growth) and IWD (value). The strategy is always 100% invested
   in exactly one of the two ETFs, long only, with no cash and no leverage.
2. On each session t, compute the one-day close-to-close returns
   r_G = IWF_close(t)/IWF_close(t-1) - 1 and r_V = IWD_close(t)/IWD_close(t-1) - 1,
   and the spread s = r_G - r_V.
3. No-trade band: B = 0.0010 (10 basis points). This equals the round-trip cost
   of switching the whole portfolio from one ETF to the other at 5 bps per unit
   traded.
4. If s < -B (growth lagged value by more than the band), the target is 100% IWF.
5. If s > +B (value lagged growth by more than the band), the target is 100% IWD.
6. If |s| <= B, return 'no change' and keep the current holding.
7. First decision: if no position is held yet, ignore the band and hold 100% IWF
   if s < 0, otherwise 100% IWD.
8. Trades execute at the next session's close, as the engine provides.

Implementation notes
* Returns use the last two closes in the window (lookback only needs 2 rows).
* The current holding is read from ctx.holdings. When the signal's target is
  the ETF already held, nothing would be traded, so the strategy returns None
  ("no change") rather than re-sending the same weights.
* If either return is NaN or not finite, the strategy returns None (no change).
  On the first decision that would leave the portfolio uninvested until a valid
  signal arrives.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

GROWTH = "IWF"
VALUE = "IWD"
BAND = 0.0010


class Strategy(BaseStrategy):
    universe = [GROWTH, VALUE]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < 2:
            return None
        last = prices.iloc[-1]
        prev = prices.iloc[-2]
        r_g = float(last[GROWTH]) / float(prev[GROWTH]) - 1.0
        r_v = float(last[VALUE]) / float(prev[VALUE]) - 1.0
        s = r_g - r_v
        if not math.isfinite(s):
            return None

        held = [t for t in self.universe if ctx.holdings.get(t, 0.0) != 0.0]
        if not held:
            target = GROWTH if s < 0.0 else VALUE
        elif s < -BAND:
            target = GROWTH
        elif s > BAND:
            target = VALUE
        else:
            return None

        if held == [target]:
            return None
        return {GROWTH: 1.0 if target == GROWTH else 0.0,
                VALUE: 1.0 if target == VALUE else 0.0}
