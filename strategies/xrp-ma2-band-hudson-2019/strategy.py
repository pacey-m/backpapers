"""Ripple 2-day moving average band, long or short.

Paper: Hudson, R. S. and Urquhart, A. (2019), "Technical trading and
cryptocurrencies", Annals of Operations Research 297, 191-220.
doi:10.1007/s10479-019-03357-1

Rules (meta.json "rules"):
1. Trade only XRP-USD and evaluate the rule at every daily close (24:00 UTC),
   weekends included.
2. For each day, compute the 2-day simple moving average of closes: the mean of
   that day's close and the previous day's close.
3. A buy signal occurs on a day whose close is at least 0.1% above that day's
   2-day average (close >= 1.001 x average). It takes effect at once, with no
   further days of confirmation. The target is then long, weight +1.0.
4. A sell signal occurs on a day whose close is at least 0.1% below that day's
   2-day average (close <= 0.999 x average), again with no further
   confirmation. The target is then short, weight -1.0.
5. On a day with neither signal, keep the direction of the most recent signal.
   The position is always 100% of NAV long or short, switching only on the
   opposite signal.
6. If no signal has yet occurred in the available price history, stay in cash
   (our choice).

Implementation notes
* The most recent signal is found from all closes up to the decision date
  (expanding = True), so no state is kept between calls. Missing closes are
  dropped, so "the previous day's close" is the previous available one.
* The target weight is returned on every daily call, which keeps the position
  at 100% of NAV (a short position drifts away from it between trades).
* Orders execute at the next daily close (engine), one day later than in the
  paper.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "XRP-USD"
SMA_DAYS = 2
BAND = 0.001
POSITION = 1.0


class Strategy(BaseStrategy):
    universe = ["XRP-USD"]
    rebalance = "D"
    lookback = 2
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].dropna()
        average = close.rolling(SMA_DAYS).mean()
        buy = (close >= (1.0 + BAND) * average).to_numpy()
        sell = (close <= (1.0 - BAND) * average).to_numpy()
        signal_days = np.flatnonzero(buy | sell)
        if signal_days.size == 0:
            return {TICKER: 0.0}
        return {TICKER: POSITION if buy[signal_days[-1]] else -POSITION}
