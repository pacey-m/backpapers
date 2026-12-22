"""Mirny Ruler Tension Index Reversal Rule.

Paper: Borodin, O. A. (2026), "Mirny's Notes (M-157): The Mirny Ruler - A
Practical Investor's Guide to Reversal Point Diagnostics and Risk Geometry",
Zenodo. doi:10.5281/zenodo.25452961

Rules (meta.json "rules"):
1. Universe: SPY, QQQ, GLD, SLV, DBC, EEM, TLT. Decide on the last session of
   each week.
2. For each ETF, let P_t be the latest adjusted close and P0 the adjusted close
   500 sessions earlier. Let t = 500/252 years. Set r_cp = 4% per year (assumed
   baseline drift).
3. Delta = ln(P_t/P0) - r_cp * t. Tension tau = Delta / 0.5772 (the
   Euler-Mascheroni constant).
4. If tau <= 1.0: target weight +1/7 (long). If 1.0 < tau <= 1.5: weight 0
   (flat). If tau > 1.5: weight -1/7 (short).
5. Each ETF is sized independently, so gross exposure is at most 1. Any
   unallocated capital stays in cash with no interest.
6. Expect long positions most of the time, with flat or short positions in the
   few assets that are strongly overextended after big rallies.

Implementation notes
* P_t = prices.iloc[-1], P0 = prices.iloc[-501] (500 sessions earlier), so the
  window needs 501 rows; lookback = 501.
* An ETF without 501 rows, or with a missing or non-positive P_t or P0, gets
  weight 0.
* Weights are re-sent at every weekly decision (a scheduled rebalance back to
  1/7 per ETF), as the rules describe target weights on each decision date.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

HORIZON = 500
YEARS = HORIZON / 252.0
R_CP = 0.04
EULER_GAMMA = 0.5772
LONG_MAX_TAU = 1.0
FLAT_MAX_TAU = 1.5
SLICE = 1.0 / 7.0


class Strategy(BaseStrategy):
    universe = ["SPY", "QQQ", "GLD", "SLV", "DBC", "EEM", "TLT"]
    rebalance = "W"
    lookback = HORIZON + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        enough = len(prices) >= HORIZON + 1
        for t in self.universe:
            out[t] = 0.0
            if not enough or t not in prices.columns:
                continue
            p_t = float(prices[t].iloc[-1])
            p_0 = float(prices[t].iloc[-(HORIZON + 1)])
            if not (math.isfinite(p_t) and math.isfinite(p_0)) or p_t <= 0.0 or p_0 <= 0.0:
                continue
            delta = math.log(p_t / p_0) - R_CP * YEARS
            tau = delta / EULER_GAMMA
            if tau <= LONG_MAX_TAU:
                out[t] = SLICE
            elif tau > FLAT_MAX_TAU:
                out[t] = -SLICE
        return out
