"""Stable/deviant inflation-expectation state allocation to real assets.

Paper: Simonian, J. and Wu, C. (2018), "Great Expectations: A Tactical Asset
Allocation Framework for Diversified Real Asset Portfolios", The Journal of
Portfolio Management 45(2), 38-. doi:10.3905/jpm.2018.45.2.038

Rules (meta.json "rules"):
1. Daily adjusted closes are used. At each month-end compute B = TIP close /
   IEF close, a proxy for expected inflation.
2. Compute z = (B_today - mean of B over the last 252 sessions) / standard
   deviation of B over the last 252 sessions.
3. Stable state: |z| < 1. Compute the 63-session mean of B. If B_today is above
   it (expectations rising), the signal is INFLATION; otherwise the signal is
   DEFENSIVE.
4. Deviant state: |z| >= 1. If z >= 1 (expectations unusually high), the signal
   is DEFENSIVE (fade the extreme). If z <= -1 (unusually low), the signal is
   INFLATION.
5. INFLATION signal: hold 25% each in TIP, DBC, GLD and VNQ. DEFENSIVE signal:
   hold 100% IEF.
6. Long-only, fully invested, no leverage. Rebalance at month-end and trade at
   the next close. Expected time in the defensive position is roughly 40-50%.

Implementation notes
* The 252- and 63-session windows end at and include the decision date, so
  B_today is part of both means (simplest reading of "over the last N sessions").
* The standard deviation is the population standard deviation (ddof=0).
* If fewer than 252 sessions of B are available, any needed price is missing
  or not positive, or the standard deviation is zero (z undefined), the
  strategy holds cash.
* The engine's one forced initial decision (two sessions before OOS_START) is
  not a month-end; there the latest close stands in for the month-end close.
* "Trade at the next close" is the engine's execution rule (EXEC_LAG).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

Z_WINDOW = 252
TREND_WINDOW = 63
Z_THRESHOLD = 1.0
INFLATION_BASKET = ["TIP", "DBC", "GLD", "VNQ"]
DEFENSIVE_ASSET = "IEF"


class Strategy(BaseStrategy):
    universe = ["TIP", "IEF", "DBC", "GLD", "VNQ"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        last = prices.iloc[-1]
        if last.isna().any():
            return {}

        b = (prices["TIP"] / prices["IEF"]).iloc[-Z_WINDOW:]
        if len(b) < Z_WINDOW or b.isna().any() or not (prices[["TIP", "IEF"]].iloc[-Z_WINDOW:] > 0).all().all():
            return {}

        b_today = float(b.iloc[-1])
        mean = float(b.mean())
        std = float(b.std(ddof=0))
        if not math.isfinite(std) or std <= 0.0:
            return {}
        z = (b_today - mean) / std

        if abs(z) < Z_THRESHOLD:
            inflation = b_today > float(b.iloc[-TREND_WINDOW:].mean())
        else:
            inflation = z <= -Z_THRESHOLD

        if inflation:
            w = 1.0 / len(INFLATION_BASKET)
            return {t: w for t in INFLATION_BASKET}
        return {DEFENSIVE_ASSET: 1.0}
