"""VIX-gated IPO ETF minus market spread.

Paper: Beaulieu, M.-C. and Mrissa Bouden, H. (2015), "Firm-specific risk and
IPO market cycles", Applied Economics. doi:10.1080/00036846.2015.1047091

Rules (meta.json "rules"):
1. Each month-end, read the ^VIX close history (signal only, weight always 0).
2. Compute the mean of the last 252 daily ^VIX closes, including the decision
   date.
3. If the current ^VIX close is below that 252-day mean (low uncertainty,
   expected hot IPO market), set target weights FPX +0.5 and SPY -0.5.
4. Otherwise (VIX at or above its mean) hold all cash: FPX 0 and SPY 0.
5. Weights are held until the next month-end decision. Gross exposure is at
   most 1.0. The strategy is expected to be out of the market roughly 40-50%
   of the time.

Implementation notes
* The "current ^VIX close" is the last row of ``prices``, which is the decision
  date's close. The engine's one forced first decision, two sessions before
  OOS_START, is not a month-end; the same rule is applied there.
* The 252-day mean uses the last 252 valid ^VIX closes, including the decision
  date. If fewer than 252 are available, or the current close is missing, the
  strategy holds cash (extraction note).
* ^VIX always gets weight 0.0. The weights are returned at every month-end, so
  the spread is reset to +0.5/-0.5 each month while the signal is on.
* lookback = 300 sessions leaves room for the 252-close window.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

VIX = "^VIX"
LONG = "FPX"
HEDGE = "SPY"
VIX_WINDOW = 252
LEG_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["FPX", "SPY", "^VIX"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {LONG: 0.0, HEDGE: 0.0, VIX: 0.0}
        vix = prices[VIX]
        current = float(vix.iloc[-1])
        valid = vix.dropna()
        if math.isnan(current) or len(valid) < VIX_WINDOW:
            return cash
        mean_vix = float(valid.iloc[-VIX_WINDOW:].mean())
        if current < mean_vix:
            return {LONG: LEG_WEIGHT, HEDGE: -LEG_WEIGHT, VIX: 0.0}
        return cash
