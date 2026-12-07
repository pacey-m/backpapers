"""Small-Cap Growth-Value Inertia Rotation (Russell 2000).

Paper: Salotra, G. and Pinsky, E. (2026), "Inertia or Reversal? Cost-Aware
Optimization of Growth-Value Rotation with Exchange-Traded Funds", Risks.
doi:10.3390/risks14110262

Rules (meta.json "rules"):
1. At each month-end (the last session of the month), take the month-end
   adjusted closes of IWO and IWN for the current month and for the previous
   month-end.
2. Compute each ETF's return over the month just completed: close at the
   current month-end divided by close at the previous month-end, minus 1.
3. If IWO's monthly return is higher than IWN's, set the target weights to
   100% IWO and 0% IWN. If IWN's return is higher, set them to 100% IWN and
   0% IWO.
4. If the two returns are exactly equal, keep the current holding. If nothing
   is held yet, hold IWO.
5. Always stay fully invested in exactly one of the two ETFs: no cash, no
   leverage, no short positions.
6. Hold the position until the next month-end decision.

Implementation notes
* Month-end closes are the last close of each calendar month in the window.
  The decision date's close is the last row, so it is the "current month-end
  close". At the engine's one forced initial decision (not a month-end) the
  latest close stands in for it, and the previous calendar month's last close
  is the previous month-end.
* If either return is NaN, or the returns tie, the current holding is kept at
  100% (IWO if nothing is held yet). The current holding is the held ticker
  with the largest absolute weight.
* lookback = 60 sessions always contains the previous month-end.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

GROWTH = "IWO"
VALUE = "IWN"
DEFAULT = GROWTH


class Strategy(BaseStrategy):
    universe = [GROWTH, VALUE]
    rebalance = "M"
    lookback = 60

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        held = [t for t in self.universe if ctx.holdings.get(t, 0.0) != 0.0]
        current = max(held, key=lambda t: abs(ctx.holdings[t])) if held else DEFAULT

        month_end = prices.groupby(prices.index.to_period("M")).last()
        pick = current
        if len(month_end) >= 2:
            ret = month_end.iloc[-1] / month_end.iloc[-2] - 1.0
            r_g = float(ret[GROWTH])
            r_v = float(ret[VALUE])
            if math.isfinite(r_g) and math.isfinite(r_v):
                if r_g > r_v:
                    pick = GROWTH
                elif r_v > r_g:
                    pick = VALUE

        return {t: (1.0 if t == pick else 0.0) for t in self.universe}
