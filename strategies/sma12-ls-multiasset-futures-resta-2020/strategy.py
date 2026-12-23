"""12-day SMA long/short rule on multi-asset futures.

Paper: Resta, M. R., Pagnottoni, P. and De Giuli, M. E. (2020), "Technical
Analysis on the Bitcoin Market: Trading Opportunities or Investors' Pitfall?",
Risks 8(2), 44. doi:10.3390/risks8020044

Rules (meta.json "rules"):
1. Each session, for each of the 7 futures, compute the 12-day simple moving
   average of back-adjusted daily closes, including today's close.
2. Signal is +1 if today's close is above the SMA, -1 if below (0 if exactly
   equal).
3. Target weight for each future is signal / 7, so gross exposure is at most 1.0.
4. Rebalance daily; trades execute at the next session's close. No stop-loss,
   no cash interest.
5. The signal uses ratios of close to its average within the back-adjusted
   series, so no price level is used across rolls.

Implementation notes
* Front-contract back-adjusted series (ES=F etc.). Back-adjustment is a scaling,
  so comparing a close with its own SMA is unaffected by rolls.
* A market with fewer than 12 valid closes in the window (or a NaN signal)
  gets weight 0 (extraction note).
* The target weights are sent every session, as the rules say "rebalance daily";
  drifted positions are reset to signal / 7 each day.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_WINDOW = 12
N_MARKETS = 7


class Strategy(BaseStrategy):
    universe = ["ES=F", "ZN=F", "GC=F", "CL=F", "6E=F", "6J=F", "ZC=F"]
    rebalance = "D"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            closes = prices[t].dropna() if t in prices.columns else pd.Series(dtype=float)
            if len(closes) < SMA_WINDOW:
                out[t] = 0.0
                continue
            close = float(closes.iloc[-1])
            sma = float(closes.iloc[-SMA_WINDOW:].mean())
            if close > sma:
                out[t] = 1.0 / N_MARKETS
            elif close < sma:
                out[t] = -1.0 / N_MARKETS
            else:
                out[t] = 0.0
        return out
