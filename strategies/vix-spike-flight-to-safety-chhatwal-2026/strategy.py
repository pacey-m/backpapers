"""VIX-spike flight to safety: short EM equities, long Treasuries.

Paper: Chhatwal, H. (2026), "Behavioral Dimensions of FPI: Do Global Risk
Sentiments Influence Indian Inflows?", DIAS Technology Review.
https://journalskart.com/journals/dias-technology-review/article/view/1350
(The paper does not trade. This ETF trade is Backpapers' own derivation from
its flight-to-safety finding; see meta.replication.)

Rules (meta.json "rules"):
1. Decision at the last session of each week, using the weekly series of ^VIX
   closes (the last close of each week).
2. Compute z = (VIX_t - mean) / standard deviation, where the mean and sample
   standard deviation are taken over the last 52 weekly VIX closes including
   the current one.
3. If z > 1, set the EEM weight to -0.5 and the TLT weight to +0.5 for the
   next week.
4. Otherwise set all weights to 0 (cash, no interest).
5. The ^VIX weight is always 0. Gross exposure is at most 1.
6. Expected to be invested roughly 15-20% of weeks.

Implementation notes
* Weekly closes are the last ^VIX close of each calendar week in the window,
  so the decision date's close is the current weekly value. The engine's one
  forced initial decision is usually not a week-end; there the latest close
  stands in for the current week's close.
* The standard deviation is the sample standard deviation (ddof=1).
* If fewer than 52 weekly values are available, or the standard deviation is
  0 or not finite, all weights are 0.
* Weights are set at every weekly decision and replace the previous ones.
* lookback = 300 sessions (about 60 weeks) always holds 52 complete weeks.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

VIX = "^VIX"
WINDOW_WEEKS = 52
Z_THRESHOLD = 1.0
LEG_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["EEM", "TLT", "^VIX"]
    rebalance = "W"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {"EEM": 0.0, "TLT": 0.0, VIX: 0.0}
        vix = prices[VIX].dropna()
        weekly = vix.groupby(vix.index.to_period("W")).last()
        if len(weekly) < WINDOW_WEEKS:
            return flat
        window = weekly.iloc[-WINDOW_WEEKS:]
        mean = float(window.mean())
        std = float(window.std(ddof=1))
        if not math.isfinite(std) or std <= 0.0:
            return flat
        z = (float(window.iloc[-1]) - mean) / std
        if math.isfinite(z) and z > Z_THRESHOLD:
            return {"EEM": -LEG_WEIGHT, "TLT": LEG_WEIGHT, VIX: 0.0}
        return flat
