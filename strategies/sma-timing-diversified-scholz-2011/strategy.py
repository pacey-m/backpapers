"""SMA timing rule on diversified ETFs.

Paper: Scholz, P. and Walther, U. (2011), "The trend is not your friend! Why
empirical timing success is determined by the underlying's price
characteristics and market efficiency is irrelevant", working paper
(econstor 10419/55525).

Rules (meta.json "rules"):
1. Universe: SPY, EFA, EEM, TLT, IEF, GLD, DBC, VNQ. Each gets a fixed slice of
   1/8 of NAV (12.5%).
2. Each trading day, compute each ETF's 200-session simple moving average of
   adjusted closes, including the current close.
3. If the ETF's close is above its SMA, hold its 12.5% slice long; otherwise
   hold 0 for that slice (cash, earning nothing).
4. No shorting, no leverage. Trades execute at the next session close. Skip an
   ETF with fewer than 200 sessions of history.
5. Expected to be out of each asset roughly 25-35% of the time.

Implementation notes
* "Fixed slice of 12.5%" is read as a daily target: every session the full
  target weights are returned, so held ETFs are reset to exactly 12.5% of NAV
  each day (drift is traded back). This follows the extraction notes.
* An ETF with fewer than 200 non-missing closes in the window, or a NaN latest
  close, gets weight 0 ("skip").
* Execution at the next session close is handled by the engine.
* lookback = 260 sessions comfortably holds the 200 closes needed.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_WINDOW = 200
SLICE = 1.0 / 8.0


class Strategy(BaseStrategy):
    universe = ["SPY", "EFA", "EEM", "TLT", "IEF", "GLD", "DBC", "VNQ"]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            if t not in prices.columns:
                out[t] = 0.0
                continue
            series = prices[t]
            close = series.iloc[-1]
            recent = series.iloc[-SMA_WINDOW:]
            if len(recent) < SMA_WINDOW or recent.isna().any():
                out[t] = 0.0
                continue
            sma = float(recent.mean())
            close_f = float(close)
            if math.isfinite(sma) and math.isfinite(close_f) and close_f > sma:
                out[t] = SLICE
            else:
                out[t] = 0.0
        return out
