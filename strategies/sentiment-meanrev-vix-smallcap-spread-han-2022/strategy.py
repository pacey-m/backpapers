"""Mean-reverting sentiment proxy trading the small-minus-large spread.

Paper: Han, X., Sakkas, N. D., Danbolt, J. and Eshraghi, A. (2022),
"Persistence of investor sentiment and market mispricing", Financial Review.
doi:10.1111/fire.12301

Rules (meta.json "rules"):
1. Decide on the last session of each week using adjusted closes of IWM and
   SPY and the ^VIX close.
2. Compute z = (VIX_today - mean of the last 252 VIX closes) / standard
   deviation of the last 252 VIX closes.
3. If z <= -1 (euphoric sentiment proxy), set IWM weight = -0.5 and SPY
   weight = +0.5.
4. If z >= +1 (fearful sentiment proxy), set IWM weight = +0.5 and SPY
   weight = -0.5.
5. Otherwise, hold nothing (both weights 0, cash).
6. ^VIX weight is always 0.
7. Trades execute at the next session's close. The strategy is expected to be
   flat roughly 55-65% of the time.

Implementation notes
* "The last 252 VIX closes" includes today's close, so the window is the
  latest 252 rows. The standard deviation is the sample standard deviation
  (pandas default, ddof=1); the rules do not specify which.
* If fewer than 252 valid VIX closes are available, or the standard deviation
  is zero or not finite, the strategy holds nothing.
* Every weekly decision returns the target weights, so the spread is reset to
  -0.5/+0.5 (or +0.5/-0.5) each week, as the rules set the weights at each
  decision. Holdings drift between decisions.
* lookback = 260 sessions, enough for the 252-close window.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252
Z_THRESHOLD = 1.0
LEG = 0.5


class Strategy(BaseStrategy):
    universe = ["IWM", "SPY", "^VIX"]
    rebalance = "W"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {"IWM": 0.0, "SPY": 0.0, "^VIX": 0.0}
        vix = prices["^VIX"].iloc[-WINDOW:].dropna()
        if len(vix) < WINDOW:
            return flat
        std = float(vix.std())
        if not math.isfinite(std) or std <= 0.0:
            return flat
        z = (float(vix.iloc[-1]) - float(vix.mean())) / std
        if z <= -Z_THRESHOLD:
            return {"IWM": -LEG, "SPY": LEG, "^VIX": 0.0}
        if z >= Z_THRESHOLD:
            return {"IWM": LEG, "SPY": -LEG, "^VIX": 0.0}
        return flat
