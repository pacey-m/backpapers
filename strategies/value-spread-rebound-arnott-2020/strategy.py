"""Value-minus-growth rebound after relative cheapening.

Paper: Arnott, R. D., Harvey, C. R., Kalesnik, V. and Linnainmaa, J. T. (2020),
"Reports of Value's Death May Be Greatly Exaggerated", Financial Analysts
Journal. doi:10.1080/0015198x.2020.1842704

Rules (meta.json "rules"):
1. Universe: IWD (value leg) and IWF (growth leg), daily adjusted closes.
2. At each month-end, compute the relative return
   R = (IWD close / IWD close 504 sessions earlier)
       - (IWF close / IWF close 504 sessions earlier), i.e. about 24 months.
3. If R < 0 (value has underperformed growth over the window), set target
   weights IWD = +0.5 and IWF = -0.5.
4. If R >= 0, hold no position (both weights 0, cash earns nothing).
5. Weights are held until the next month-end decision; the engine executes at
   the next session's close.
6. Expected to be out of the market roughly half the time.

Implementation notes
* "504 sessions earlier" is the row 504 positions before the decision date's
  row, so 505 rows are needed. With fewer rows (or a missing / non-positive
  price) the strategy holds no position (zero weights).
* lookback = 520 sessions leaves a margin above the 505 rows required.
* The engine's one forced initial decision (not a month-end) applies the same
  rule to the latest close.
* Gross exposure is 1.0 when invested (dollar-neutral long-short).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 504
LEG_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["IWD", "IWF"]
    rebalance = "M"
    lookback = 520

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {"IWD": 0.0, "IWF": 0.0}
        if len(prices) < WINDOW + 1:
            return flat
        now = prices.iloc[-1]
        then = prices.iloc[-(WINDOW + 1)]
        values = [float(now["IWD"]), float(now["IWF"]), float(then["IWD"]), float(then["IWF"])]
        if any((not math.isfinite(v)) or v <= 0.0 for v in values):
            return flat
        rel = values[0] / values[2] - values[1] / values[3]
        if rel < 0.0:
            return {"IWD": LEG_WEIGHT, "IWF": -LEG_WEIGHT}
        return flat
