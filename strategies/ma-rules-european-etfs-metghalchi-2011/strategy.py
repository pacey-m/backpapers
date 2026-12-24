"""Moving average rules on European country ETFs (close vs 200-day SMA, long or flat).

Paper: Metghalchi, M., Marcucci, J. and Chang, Y.-H. (2011), "Are moving average
trading rules profitable? Evidence from the European stock markets", Applied
Economics. doi:10.1080/00036846.2010.543084

Rules (meta.json "rules"):
1. Universe: ten ETFs, EWU, EWG, EWQ, EWP, EWI, EWL, EWN, EWD, EWK and EWO.
   Each gets an equal slice of 10% of NAV.
2. Decide every session using daily adjusted closes.
3. For each ETF, compute the simple moving average of the last 200 closes,
   including today's.
4. If today's close is above its 200-day average, hold the ETF's 10% slice long.
   Otherwise hold 0% in it, and leave that slice in cash.
5. No shorting and no leverage. Total exposure is therefore between 0% and 100%.
   Cash earns nothing.
6. The portfolio is expected to be out of an ETF roughly a third of the time or
   more, and out of most of them in broad bear markets.

Implementation notes
* The universe is the unique list of ten tickers (the extraction step noted a
  duplicate EWL in an earlier draft of the instruments list).
* Every session each ETF's target is exactly 10% of NAV (signal on) or 0%
  (signal off). This is the literal reading of "hold the ETF's 10% slice" and
  is the reading that keeps total exposure within 0-100% (letting held slices
  drift and adding new 10% slices on top could exceed 100% of NAV). It means
  small daily trades that reset drifted slices back to 10%.
* An ETF without 200 valid closes in the window (or a missing close today) gets
  0% (its slice stays in cash).
* A close exactly equal to its average counts as "not above": weight 0.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_DAYS = 200
SLICE = 0.10


class Strategy(BaseStrategy):
    universe = ["EWU", "EWG", "EWQ", "EWP", "EWI", "EWL", "EWN", "EWD", "EWK", "EWO"]
    rebalance = "D"
    lookback = 210

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            if t not in prices.columns:
                out[t] = 0.0
                continue
            window = prices[t].iloc[-SMA_DAYS:]
            if len(window) < SMA_DAYS or window.isna().any():
                out[t] = 0.0
                continue
            close = float(window.iloc[-1])
            sma = float(window.mean())
            if not (math.isfinite(close) and math.isfinite(sma)):
                out[t] = 0.0
                continue
            out[t] = SLICE if close > sma else 0.0
        return out
