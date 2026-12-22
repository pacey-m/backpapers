"""200-day MA long-or-flat trend on six futures markets.

Paper: Bilal, S. (2026), "Risk, Return and Volatility Regimes in Goldman Sachs
Stock, 1999-2026: A Visual Exploratory Analysis", Figshare.
doi:10.6084/m9.figshare.35443747

Rules (meta.json "rules"):
1. Universe: ES=F, ZN=F, GC=F, CL=F, 6E=F, ZC=F (front contracts).
2. Each day, for each market compute the 200-session simple moving average of
   the back-adjusted close, including the current day's close.
3. If the close is above its 200-day SMA, the target weight for that market is
   +1/6 (about 16.67%) of NAV; otherwise the weight is 0.
4. No short positions. Weights are evaluated daily and the rest of the capital
   stays in cash (no interest).
5. Because prices are back-adjusted, the comparison close versus SMA uses the
   adjusted series as given; no price-level thresholds are used.
6. Expected to be out of each market roughly 35-45% of the time; total gross
   exposure is at most 1.

Implementation notes
* The full target ({ticker: 1/6 or 0}) is returned on every session, so active
  positions are reset to exactly 1/6 of NAV each day. This follows the simplest
  reading of "target weight ... weights are evaluated daily".
* Each market's weight is 1/6 regardless of how many markets are active, so
  gross exposure is at most 1.
* A market with fewer than 200 valid closes in the window, or a NaN close, is
  treated as flat (weight 0).
* lookback = 210 sessions leaves room for the 200-session SMA.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_WINDOW = 200
WEIGHT = 1.0 / 6.0


class Strategy(BaseStrategy):
    universe = ["ES=F", "ZN=F", "GC=F", "CL=F", "6E=F", "ZC=F"]
    rebalance = "D"
    lookback = 210

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            window = prices[t].iloc[-SMA_WINDOW:]
            close = float(window.iloc[-1]) if len(window) else math.nan
            if len(window) < SMA_WINDOW or window.isna().any() or not math.isfinite(close):
                out[t] = 0.0
                continue
            sma = float(window.mean())
            out[t] = WEIGHT if close > sma else 0.0
        return out
