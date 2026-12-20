"""State-dependent bond risk premium timing (term spread, uncertainty-gated).

Paper: Borup, D., Eriksen, J. N., Kjaer, M. M. and Thyrsgaard, M. (2020),
"Predicting Bond Return Predictability", Management Science.
doi:10.1287/mnsc.2023.4713

Rules (meta.json "rules"):
1. Decide on the last session of each month using daily closes of ^TNX, ^IRX,
   ^VIX (signals only, weight always 0) and trade TLT and SHY.
2. Term spread s(t) = ^TNX close minus ^IRX close, both as quoted by Yahoo
   (percent yield units).
3. Compute the trailing mean of s over the last 500 sessions, ending on the
   decision date. Signal is +1 if s(t) is above that mean and -1 otherwise.
4. Uncertainty state: compare the current ^VIX close to the median of ^VIX over
   the last 500 sessions. The state is low uncertainty if VIX is at or below
   the median, high uncertainty otherwise.
5. If the state is low uncertainty and the signal is +1: weight TLT +0.5 and
   SHY -0.5. If the signal is -1: weight TLT -0.5 and SHY +0.5.
6. If the state is high uncertainty, hold no position (all weights 0, cash
   earns nothing). The strategy is expected to be flat roughly half the time.
7. Weights are held until the next month-end decision. Gross exposure is at
   most 1.0.

Implementation notes
* Rows with a NaN in ^TNX, ^IRX or ^VIX are dropped first. If fewer than 500
  sessions remain, or the latest TLT/SHY close is missing, the strategy is flat.
* The 500-session window (for both the spread mean and the VIX median) is the
  last 500 valid rows, including the decision date.
* The engine's one forced initial decision (not a month-end) applies the same
  rule to the latest close.
* ^TNX, ^IRX and ^VIX always get weight 0.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 500
LEG = 0.5
SIGNALS = ["^TNX", "^IRX", "^VIX"]


class Strategy(BaseStrategy):
    universe = ["TLT", "SHY", "^TNX", "^IRX", "^VIX"]
    rebalance = "M"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        data = prices.dropna(subset=SIGNALS)
        if len(data) < WINDOW:
            return out
        window = data.iloc[-WINDOW:]

        spread = window["^TNX"] - window["^IRX"]
        s_now = float(spread.iloc[-1])
        signal = 1.0 if s_now > float(spread.mean()) else -1.0

        vix = window["^VIX"]
        low_uncertainty = float(vix.iloc[-1]) <= float(vix.median())
        if not low_uncertainty:
            return out

        last = prices.iloc[-1]
        if not (math.isfinite(float(last["TLT"])) and math.isfinite(float(last["SHY"]))):
            return out

        out["TLT"] = signal * LEG
        out["SHY"] = -signal * LEG
        return out
