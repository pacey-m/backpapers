"""Explosive volatility regime switch (GARCH change-epoch proxy).

Paper: Richter, S., Wang, W. and Wu, W. B. (2021), "Testing for parameter
change epochs in GARCH time series", Econometrics Journal.
doi:10.1093/ectj/utad006

Rules (meta.json "rules"):
1. Each session compute SPY daily log returns r.
2. Short variance = mean of r^2 over the last 21 sessions. Baseline variance =
   mean of r^2 over the 250 sessions before those 21 (sessions t-270 to t-21).
3. Ratio = short variance / baseline variance.
4. State machine: enter the abnormal regime when ratio > 2.0. Leave it when
   ratio < 1.25. Otherwise keep the previous state. The initial state is normal.
5. Normal state: weight 1.0 in SPY, 0 in IEF.
6. Abnormal state: weight 0 in SPY, 1.0 in IEF.
7. Decide at each daily close; the trade executes at the next close. Expected
   to be in the abnormal regime roughly 10-20% of the time.

Implementation notes
* The strategy keeps no state between calls, so the hysteresis is rebuilt on
  every call. It loops over the ratio series inside the ``lookback`` window,
  starting in the normal state at the first session with a valid ratio.
* A ratio needs 271 log returns (272 closes). With lookback = 700 the state
  machine runs over about 428 sessions before t. Because the window is finite,
  the state at the start of the window is always "normal". This is the simplest
  reading of "the initial state is normal" for a stateless function.
* If fewer than 272 closes are available, the state is normal and the strategy
  holds SPY.
* A ratio that is NaN or has a zero baseline keeps the previous state.
* The strategy returns None (no trade) when the current holdings already match
  the target state. Otherwise it switches fully to the target asset.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT_WINDOW = 21
BASE_WINDOW = 250
ENTER_RATIO = 2.0
EXIT_RATIO = 1.25
RISK = "SPY"
SAFE = "IEF"


class Strategy(BaseStrategy):
    universe = ["SPY", "IEF"]
    rebalance = "D"
    lookback = 700

    def _abnormal(self, spy: pd.Series) -> bool:
        r = np.log(spy.astype(float)).diff()
        r2 = r * r
        short_var = r2.rolling(SHORT_WINDOW).mean()
        base_var = r2.shift(SHORT_WINDOW).rolling(BASE_WINDOW).mean()
        abnormal = False
        for s, b in zip(short_var.to_numpy(), base_var.to_numpy()):
            if not (math.isfinite(s) and math.isfinite(b)) or b <= 0.0:
                continue
            ratio = s / b
            if not abnormal and ratio > ENTER_RATIO:
                abnormal = True
            elif abnormal and ratio < EXIT_RATIO:
                abnormal = False
        return abnormal

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        abnormal = self._abnormal(prices[RISK])
        target, other = (SAFE, RISK) if abnormal else (RISK, SAFE)
        held_target = abs(ctx.holdings.get(target, 0.0)) > 0.0
        held_other = abs(ctx.holdings.get(other, 0.0)) > 0.0
        if held_target and not held_other:
            return None
        return {target: 1.0, other: 0.0}
