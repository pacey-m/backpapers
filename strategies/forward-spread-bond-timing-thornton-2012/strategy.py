"""Forward-rate spread timing of Treasury bonds.

Paper: Thornton, D. L. and Valente, G. (2012), "Out-of-Sample Predictions of
Bond Excess Returns and Forward Rates: An Asset Allocation Perspective",
Review of Financial Studies. doi:10.1093/rfs/hhs069

Rules (meta.json "rules"):
1. At each month-end, read the closes of ^IRX (3-month yield), ^FVX (5-year
   yield) and ^TNX (10-year yield), all in percent.
2. Compute the implied 5-to-10-year forward rate f = (10*TNX - 5*FVX)/5.
3. Compute the forward spread s = f - IRX.
4. Compute s on every session in the window, then take the median of the last
   500 sessions of s, including the current one. If fewer than 250 sessions are
   available, hold no position.
5. If the current s is above the rolling median, set the IEF weight to +1.0,
   meaning the model predicts a positive excess return, so take duration.
   Otherwise set the IEF weight to -1.0.
6. The weights of all yield indices are always 0. Cash earns nothing.
7. The strategy is expected to be short roughly half of the time.

Implementation notes
* Yields are used as quoted (percent), as rule 1 states. The extraction note's
  "divide by 10 if above 20" fix is not applied: it is not part of the rules,
  and the Yahoo indices are in percent over the backtest period.
* Yield gaps are forward-filled (the engine normally supplies no gaps). Sessions
  where s is still NaN are dropped; "sessions available" counts valid s values.
* "Above" is strict: s equal to the median gives -1.0.
* lookback = 520 sessions, so the last 500 values of s are always available.
  The engine's forced initial decision (not a month-end) uses the latest close.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MEDIAN_WINDOW = 500
MIN_SESSIONS = 250
LONG = 1.0
SHORT = -1.0


class Strategy(BaseStrategy):
    universe = ["IEF", "^IRX", "^FVX", "^TNX"]
    rebalance = "M"
    lookback = 520

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        yields = prices[["^IRX", "^FVX", "^TNX"]].ffill()
        forward = (10.0 * yields["^TNX"] - 5.0 * yields["^FVX"]) / 5.0
        spread = (forward - yields["^IRX"]).iloc[-MEDIAN_WINDOW:]

        current = spread.iloc[-1]
        valid = spread.dropna()
        if pd.isna(current) or len(valid) < MIN_SESSIONS:
            return {"IEF": 0.0}

        median = float(valid.median())
        return {"IEF": LONG if float(current) > median else SHORT}
