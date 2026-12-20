"""Emerging market ETF time-series momentum (AMH-inspired).

Paper: Lekhal, M. and El Oubani, A. (2020), "Does the Adaptive Market
Hypothesis explain the evolution of emerging markets efficiency? Evidence from
the Moroccan financial market", Heliyon. doi:10.1016/j.heliyon.2020.e04429

Rules (meta.json "rules"):
1. Universe: EEM, EZA, TUR and EWZ, each given a 25% gross slice of NAV.
2. At each month-end (last NYSE session), compute each ETF's return over the
   previous 126 sessions using adjusted closes.
3. If the 126-session return is above 0, set that ETF's weight to +0.25. If it
   is below 0, set it to -0.25. If it is exactly 0, set it to 0.
4. Hold until the next month-end. Total gross exposure is at most 1.0 and no
   cash interest is assumed.
5. Each ETF is expected to be short roughly 30-40% of the time.
   (Descriptive expectation only; not a rule to enforce.)

Implementation notes
* The 126-session return is close[t] / close[t-126] - 1, which needs 127 rows.
  An ETF without 127 valid prices (or with a non-positive/NaN price) gets
  weight 0, as the extraction notes ask.
* The engine's one forced initial decision is not a month-end; the same rule is
  applied to the latest close there.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LOOKBACK_SESSIONS = 126
SLICE = 0.25


class Strategy(BaseStrategy):
    universe = ["EEM", "EZA", "TUR", "EWZ"]
    rebalance = "M"
    lookback = 150

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            col = prices[t] if t in prices.columns else None
            if col is None or len(col) < LOOKBACK_SESSIONS + 1:
                out[t] = 0.0
                continue
            now = float(col.iloc[-1])
            past = float(col.iloc[-1 - LOOKBACK_SESSIONS])
            if not (math.isfinite(now) and math.isfinite(past)) or past <= 0.0:
                out[t] = 0.0
                continue
            ret = now / past - 1.0
            if ret > 0.0:
                out[t] = SLICE
            elif ret < 0.0:
                out[t] = -SLICE
            else:
                out[t] = 0.0
        return out
