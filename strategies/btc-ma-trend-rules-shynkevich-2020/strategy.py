"""Bitcoin spot trend-chasing moving-average rule (50-day SMA, long/short).

Paper: Shynkevich, A. (2020), "Impact of bitcoin futures on the informational
efficiency of bitcoin spot market", Journal of Futures Markets.
doi:10.1002/fut.22164

Rules (meta.json "rules"):
1. Each day (UTC close), compute the 50-day simple moving average of BTC-USD
   daily closes, including today's close.
2. If today's close is above the 50-day average, target weight +1.0 in BTC-USD;
   if below, target weight -1.0 (short).
3. If the close equals the average, keep the previous position.
4. Weights are always +1 or -1 after the first 50 days; no other instruments,
   no leverage beyond 1x. Expected to be short roughly 40-50% of the time.

Implementation notes
* Crypto calendar: every UTC day is a session, so 50 days = 50 rows of prices.
* Before 50 closes are available (or if a close is missing), hold no position.
* The rule is treated as a position signal: when the signal agrees with the
  side already held, return None so the position is kept (drifting with its
  price) rather than rebalanced back to exactly +/-1 every day. A trade happens
  only when the side changes (or on the first decision), and then the target
  is exactly +1.0 or -1.0. This is our reading of "target weight": it avoids
  paying 25 bps a day on drift rebalancing, which the rules do not mention.
* Decisions are made at each UTC daily close; the engine fills at the next
  session's close.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
SMA_DAYS = 50


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 60

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[TICKER].iloc[-SMA_DAYS:]
        held = float(ctx.holdings.get(TICKER, 0.0))

        if len(closes) < SMA_DAYS or closes.isna().any():
            return None if held == 0.0 else {TICKER: 0.0}

        close = float(closes.iloc[-1])
        sma = float(closes.mean())

        if close > sma:
            target = 1.0
        elif close < sma:
            target = -1.0
        else:
            return None  # close equals the average: keep the previous position

        if (target > 0 and held > 0) or (target < 0 and held < 0):
            return None  # already on the right side: keep the position
        return {TICKER: target}
