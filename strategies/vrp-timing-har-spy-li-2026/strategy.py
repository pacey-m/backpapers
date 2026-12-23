"""Variance risk premium timing with a model-based expected variance (close-only proxy).

Paper: Li, Z., Yao, X. and Izzeldin, M. (2026), "Restoring Predictability: A
Variance Risk Premium Modified for Overnight Returns", Journal of Forecasting.
doi:10.1002/for.70237

Rules (meta.json "rules"):
1. Decide on the last session of each week. Use SPY closes and ^VIX closes
   (signal only).
2. Compute SPY daily log returns r_t from closes.
3. Realised variance measures, as daily-variance units (mean of squared
   returns): RV1 = r_t^2, RV5 = mean of r^2 over the last 5 sessions,
   RV22 = mean of r^2 over the last 22 sessions.
4. Expected daily variance EV = 0.2*RV1 + 0.3*RV5 + 0.5*RV22 (fixed linear
   HAR-style weights, no estimation).
5. Implied daily variance IV = (VIX/100)^2 / 252, using the VIX close on the
   decision date.
6. VRP_t = IV - EV, computed for every session in the available history.
7. Signal: if VRP on the decision date is above the median of VRP over the
   previous 500 sessions (including the current one), target weight +1.0 SPY;
   otherwise 0 (cash). Never short.
8. Expected to be out of the market roughly 40-50% of weeks. Require at least
   300 sessions of VRP history, otherwise stay in cash.

Implementation notes
* Rows are NYSE sessions (the engine aligns SPY and ^VIX on them); a missing
  ^VIX close is forward-filled from the previous session, as the extraction
  notes ask. ^VIX always gets weight 0.
* The median window is the last 500 sessions with a defined VRP, the decision
  date included. "Above" is strict: a VRP equal to the median means cash.
  With fewer than 300 defined VRP values in that window, or an undefined VRP
  on the decision date, the target is cash.
* lookback = 530 sessions: 22 returns (23 closes) are needed before the first
  VRP value, so 522 rows give a full 500-session window.
* SPY is set to its +1.0 target (or 0) at every weekly decision, so weekly
  drift is rebalanced back to the target.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

W_RV1 = 0.2
W_RV5 = 0.3
W_RV22 = 0.5
MEDIAN_WINDOW = 500
MIN_HISTORY = 300
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "^VIX"]
    rebalance = "W"
    lookback = 530

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {"SPY": 0.0, "^VIX": 0.0}

        spy = prices["SPY"]
        vix = prices["^VIX"].ffill()

        r = np.log(spy / spy.shift(1))
        r2 = r ** 2
        rv1 = r2
        rv5 = r2.rolling(5, min_periods=5).mean()
        rv22 = r2.rolling(22, min_periods=22).mean()
        ev = W_RV1 * rv1 + W_RV5 * rv5 + W_RV22 * rv22

        iv = (vix / 100.0) ** 2 / 252.0
        vrp = iv - ev

        current = vrp.iloc[-1]
        if not np.isfinite(current):
            return flat

        history = vrp.dropna().iloc[-MEDIAN_WINDOW:]
        if len(history) < MIN_HISTORY:
            return flat

        median = float(history.median())
        if float(current) > median:
            return {"SPY": LONG_WEIGHT, "^VIX": 0.0}
        return flat
