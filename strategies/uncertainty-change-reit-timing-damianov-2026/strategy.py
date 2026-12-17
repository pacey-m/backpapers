"""REIT timing on changes in financial uncertainty (VIX proxy).

Paper: Damianov, D. S., Pybis, S. and Zheng, Y. (2026), "Uncertainty and Real
Estate Return Predictability: Evidence from U.S. REITs", The Journal of Real
Estate Finance and Economics. doi:10.1007/s11146-026-10079-2

Rules (meta.json "rules"):
1. At each month-end, take the VIX close on the last session of this month and
   on the last session of the previous month, and compute
   dVIX = VIX_now / VIX_prev - 1.
2. If dVIX > 0 (uncertainty rose), set the VNQ weight to -1.0 (short) for the
   next month.
3. If dVIX <= 0 (uncertainty fell or was flat), set the VNQ weight to +1.0
   (long) for the next month.
4. The VIX weight is always 0. All capital is in VNQ at +1 or -1; there is no
   cash balance. The strategy is invested in either direction every month, so
   it is not expected to be out of the market.
5. Rebalance at month-end closes, with execution at the next session's close
   as the engine does.

Implementation notes
* Month-end VIX closes are the last available close of each calendar month in
  the window. The decision date's close is the latest row, so it is VIX_now;
  VIX_prev is the last close of the previous calendar month. (The engine's one
  forced initial decision is not a month-end; there the latest close stands in
  for VIX_now.)
* If there is no prior month-end VIX close in the window, or a VIX value is
  missing or non-positive, no position is held (VNQ weight 0).
* ^VIX is a signal only; its weight is always 0.
* lookback = 60 sessions always spans the previous month-end.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = "VNQ"
SIGNAL = "^VIX"
POSITION = 1.0


class Strategy(BaseStrategy):
    universe = ["VNQ", "^VIX"]
    rebalance = "M"
    lookback = 60

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        vix = prices[SIGNAL]
        month_end = vix.groupby(vix.index.to_period("M")).last()
        flat = {TRADED: 0.0, SIGNAL: 0.0}
        if len(month_end) < 2:
            return flat
        vix_now = float(month_end.iloc[-1])
        vix_prev = float(month_end.iloc[-2])
        if not (math.isfinite(vix_now) and math.isfinite(vix_prev)) or vix_prev <= 0.0:
            return flat
        d_vix = vix_now / vix_prev - 1.0
        weight = -POSITION if d_vix > 0.0 else POSITION
        return {TRADED: weight, SIGNAL: 0.0}
