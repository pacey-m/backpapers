"""Bitcoin one-day momentum.

Paper: García, D. and Schweitzer, F. (2015), "Social signals and algorithmic
trading of Bitcoin", Royal Society Open Science 2, 150288. doi:10.1098/rsos.150288

Rules (meta.json "rules"):
1. Once a day, at the UTC day's close (24:00 UTC), compute the signal as the sign
   of today's BTC-USD close minus the previous day's close. The signal is the
   prediction for the next day's price change.
2. If the signal is positive, target a weight of +1.0 in BTC-USD: buy if nothing
   is held, and keep the position if already long.
3. If the signal is negative and the strategy is long (the most recent earlier
   non-zero signal was positive), sell the holding and target a weight of 0. Do
   not open a short on that day.
4. If the signal is negative and no Bitcoin is held (the most recent earlier
   non-zero signal was also negative), target a weight of -1.0, a short lasting
   one day. It is renewed only if the next day's signal calls for it again.
5. If the signal is zero (unchanged close), keep a long position if the most
   recent non-zero signal was positive. Otherwise target 0, because a short never
   lasts beyond one day.
6. All of the capital is used for each position: long and short exposure are each
   100% of NAV, with no scaling, filter or stop.

Implementation notes
* One bar per UTC day, decided at "close"; the order fills one minute into the
  next day.
* Whether the strategy is "long" is read from the most recent earlier non-zero
  signal, as rules 3 to 5 define it, so no state is stored. If there is no earlier
  non-zero signal, no Bitcoin counts as held (the paper's trader starts in
  dollars): a negative signal then targets -1.0 and a zero signal targets 0.
* "Keep the position" returns None when a long is already held, so it is not
  traded. If a long is called for and none is held, the target is +1.0.
* A short that is renewed is reset to -1.0 rather than closed and reopened.
* lookback = 30 days is ample to find the last non-zero signal.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["BTC-USD"]
    rebalance = "I"
    lookback = 30
    decision_times = ["close"]
    bar = "1Day"

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        close = prices[TICKER].dropna()
        if len(close) < 2:
            return {TICKER: 0.0}

        signs = np.sign(close.diff().iloc[1:])
        today = float(signs.iloc[-1])
        earlier = signs.iloc[:-1]
        nonzero = earlier[earlier != 0.0]
        previous = float(nonzero.iloc[-1]) if len(nonzero) > 0 else 0.0

        if today > 0.0 or (today == 0.0 and previous > 0.0):
            if ctx.holdings.get(TICKER, 0.0) > 0.0:
                return None
            return {TICKER: LONG_WEIGHT}
        if today < 0.0 and previous <= 0.0:
            return {TICKER: SHORT_WEIGHT}
        return {TICKER: 0.0}
