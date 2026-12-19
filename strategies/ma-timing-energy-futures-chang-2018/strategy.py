"""200-day moving average timing on energy futures.

Paper: Chang, C.-L., Ilomaki, J., Laurila, H. and McAleer, M. J. (2018),
"Moving Average Market Timing in European Energy Markets: Production Versus
Emissions", Energies 11(12), 3281. doi:10.3390/en11123281

Rules (meta.json "rules"):
1. Universe: BZ=F, CL=F, NG=F, HO=F, RB=F (front contract, back-adjusted).
   Each market gets a fixed slice of 20% of NAV.
2. Decide on every session (daily rebalance), using the close of the decision day.
3. For each market, compute the simple moving average of the last 200 daily
   closes, including the decision-day close.
4. If the close is above this 200-day average, the market's target weight is
   +0.20. Otherwise its weight is 0 and the slice stays in cash, which earns
   nothing.
5. No shorting and no leverage: total gross exposure is between 0 and 1.
6. Each market is expected to be out roughly 40-50% of the time. A market has
   no signal until 200 closes are available.

Implementation notes
* The SMA and the comparison use only back-adjusted closes of the same series
  (a ratio of the close to its own average), so the back-adjustment does not
  affect the signal.
* Rules 2 and 4 are read literally: on every session each market's target is
  exactly 0.20 or 0, so a held slice is reset to 0.20 daily (drift is
  rebalanced away). This keeps gross exposure at most 1 at every decision.
* A market with fewer than 200 non-missing closes in the window, or a missing
  or non-positive decision-day close, gets weight 0.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_WINDOW = 200
SLICE = 0.20


class Strategy(BaseStrategy):
    universe = ["BZ=F", "CL=F", "NG=F", "HO=F", "RB=F"]
    rebalance = "D"
    lookback = 210

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            if t not in prices.columns:
                out[t] = 0.0
                continue
            series = prices[t]
            close = float(series.iloc[-1])
            window = series.iloc[-SMA_WINDOW:].dropna()
            if len(window) < SMA_WINDOW or not math.isfinite(close) or close <= 0.0:
                out[t] = 0.0
                continue
            sma = float(window.mean())
            out[t] = SLICE if close > sma else 0.0
        return out
