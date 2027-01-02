"""12/26-day EMA crossover on a euro exchange rate.

Paper: Moanţă, C.-P. and Ioana, G.-M. (2018), "Characteristics of Forex Market
and Trading Strategies Based on Technical Analysis", Revista Tinerilor
Economişti 30, 27-42. http://feaa.ucv.ro/RTE/030-3.pdf

Rules (meta.json "rules"):
1. Trade one currency pair, EUR_USD (our choice: the paper tests EUR/RON, which
   is not available). A positive weight is long euros against dollars.
2. On every weekday session, compute the 12-day and the 26-day exponential
   moving averages of the pair's daily rate up to and including that day. Use a
   smoothing factor of 2/(n+1), updated recursively from the first available
   observation (our choice).
3. If the 12-day average is above the 26-day average, the target weight is +1.0
   (long). If it is below, the target weight is -1.0 (short). If the two are
   exactly equal, keep the previous position. The 100% position size is our
   choice.
4. Decide daily and hold the position until the two averages cross the other
   way. No filter, stop, profit target or volatility scaling is applied.

Implementation notes
* expanding = True, so the averages are computed over all history the engine
  holds, starting at its first observation (ewm with adjust=False).
* No position is taken with fewer than 26 observations.
* The position follows the sign of EMA12 - EMA26 (a state, not only the crossing
  day), so the first decision takes a position at once.
* "Hold the position" is read as: while the held position already has the
  target's direction, return None (no daily re-sizing back to 100% of NAV).
  A trade is sent only when there is no position or its direction must flip.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

PAIR = "EUR_USD"
FAST_SPAN = 12
SLOW_SPAN = 26
SIZE = 1.0


class Strategy(BaseStrategy):
    universe = ["EUR_USD"]
    rebalance = "D"
    lookback = SLOW_SPAN
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        rate = prices[PAIR].dropna()
        if len(rate) < SLOW_SPAN:
            return None

        fast = float(rate.ewm(span=FAST_SPAN, adjust=False).mean().iloc[-1])
        slow = float(rate.ewm(span=SLOW_SPAN, adjust=False).mean().iloc[-1])
        if fast > slow:
            target = SIZE
        elif fast < slow:
            target = -SIZE
        else:
            return None

        held = ctx.holdings.get(PAIR, 0.0)
        if held * target > 0.0:
            return None
        return {PAIR: target}
