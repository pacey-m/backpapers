"""Credit spread tightening momentum (HYG vs Treasuries).

Paper: Clifford, P. (2026), "Bond Spread Tightening, Capital Appreciation and
Fixed-Income Valuation: A VAR-GARCH Analysis of Realized and Unrealized Capital
Gains Comparative Assessment of Safe and Risky Bonds (10-Year and 20-Year
Maturities)", SSRN. doi:10.2139/ssrn.7789238

Rules (meta.json "rules"):
1. Each week, at the last session of the week, compute the ratio
   R = adjusted close of HYG divided by adjusted close of IEF.
2. Compute the 100-session simple moving average of R, including the current
   session.
3. Tightening regime: R is above its 100-session moving average. Set target
   weights HYG = +0.8 and IEF = -0.4. The short IEF leg partly offsets
   Treasury rate risk, because IEF has about twice HYG's duration.
4. Widening regime: R is at or below its moving average. Set both weights to 0
   (all cash, no interest earned).
5. Gross exposure is at most 1.2. Expect the strategy to be out of the market
   roughly 30-40% of the time.

Implementation notes
* rebalance = "W": the engine calls weights on the last session of each week
  (plus one forced initial decision, which may not be a week-end; the latest
  close is used there). Positions drift with prices between weekly decisions.
* At each decision the target weights are returned, so in the tightening regime
  the position is reset to +0.8 / -0.4 every week (the simplest reading of
  "set target weights").
* If fewer than 100 sessions with valid prices for both ETFs are available, or
  the latest ratio is not finite, the strategy holds cash.
* lookback = 120 sessions comfortably covers the 100-session average.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_SESSIONS = 100
HYG_WEIGHT = 0.8
IEF_WEIGHT = -0.4


class Strategy(BaseStrategy):
    universe = ["HYG", "IEF"]
    rebalance = "W"
    lookback = 120

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {"HYG": 0.0, "IEF": 0.0}
        ratio = (prices["HYG"] / prices["IEF"]).iloc[-SMA_SESSIONS:]
        if len(ratio) < SMA_SESSIONS or ratio.isna().any():
            return flat
        current = float(ratio.iloc[-1])
        sma = float(ratio.mean())
        if not (math.isfinite(current) and math.isfinite(sma)):
            return flat
        if current > sma:
            return {"HYG": HYG_WEIGHT, "IEF": IEF_WEIGHT}
        return flat
