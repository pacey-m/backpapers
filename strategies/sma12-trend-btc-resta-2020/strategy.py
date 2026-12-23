"""Bitcoin 12-day moving average crossover (long/short).

Paper: Resta, M. R., Pagnottoni, P. and De Giuli, M. E. (2020), "Technical
Analysis on the Bitcoin Market: Trading Opportunities or Investors' Pitfall?",
Risks 8(2), 44. doi:10.3390/risks8020044

Rules (meta.json "rules"):
1. Use daily BTC-USD closes (UTC days).
2. On each day t, compute the 12-day simple moving average of closes (the close
   at t and the 11 before it).
3. If the close at t is above the SMA, the target weight in BTC-USD is +1.0 (long).
4. If the close at t is below the SMA, the target weight is -1.0 (short).
5. If the close equals the SMA exactly, keep the previous position.
6. No other instruments are held and no cash is invested. Rebalance daily;
   trades execute at the next session close.
7. Expect to be short roughly 40-50% of the time, so the strategy is not just
   long Bitcoin.

Implementation notes
* The crypto calendar has one session per UTC day, so "12-day" means the last
  12 daily rows of ``prices`` (the decision day's close included).
* Rule 6 says "rebalance daily" to a target of +1.0 or -1.0, so the weight is
  returned every day (the simplest literal reading). This resets the position
  to exactly +/-100% of NAV each day, which trades a small amount when the
  price has drifted.
* Rule 5 (close exactly equal to the SMA): return None, so the current
  position is kept untouched. The same applies if fewer than 12 closes are
  available or a value is not finite.
* lookback = 20 days comfortably contains the 12 closes needed.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
SMA_DAYS = 12


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 20

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[TICKER].iloc[-SMA_DAYS:]
        if len(closes) < SMA_DAYS or closes.isna().any():
            return None
        sma = float(closes.mean())
        close = float(closes.iloc[-1])
        if not (math.isfinite(sma) and math.isfinite(close)):
            return None
        if close > sma:
            return {TICKER: 1.0}
        if close < sma:
            return {TICKER: -1.0}
        return None
