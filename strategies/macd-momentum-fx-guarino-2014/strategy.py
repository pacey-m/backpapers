"""Trend-filtered MACD crossover in major currencies.

Paper: Guarino, M. J., Poon, M. R. and Alibozek, A. R. (2014), "Forex Trading
System Development", Digital WPI (Interactive Qualifying Project, Worcester
Polytechnic Institute). https://digitalcommons.wpi.edu/iqp-all/1352

Rules (meta.json "rules"):
1. Trade five pairs: EUR_USD, GBP_USD, AUD_USD, USD_JPY and USD_CAD. Each pair
   has a fixed slot of 20% of NAV (our choice): its weight is +0.20 when long,
   -0.20 when short and 0 when flat.
2. Work on daily bars (our choice), treating every pair separately. Signals are
   evaluated at each day's close.
3. For each pair compute MACD = EMA(12) of the close minus EMA(26) of the close,
   a signal line = EMA(9) of the MACD, and D = MACD minus the signal line. Each
   EMA uses smoothing factor 2/(n+1). A cross up on day t means D(t) > 0 and
   D(t-1) <= 0. A cross down means D(t) < 0 and D(t-1) >= 0.
4. Trend filter: compute the 50-day and 200-day simple moving averages of the
   close, both including day t. The trend on day t is bullish if the 50-day
   average is above the 200-day average and bearish if it is below. If they are
   equal, nothing changes that day.
5. Long entry: go long on day t if the trend is bullish, D crosses up, and day
   t-1 was an up bar (close above open). The previous day's close stands in for
   the open (our choice), so the condition is close(t-1) > close(t-2). An open
   short is reversed into the long.
6. Short entry: go short on day t if the trend is bearish, D crosses down, and
   day t-1 was a down bar, that is close(t-1) < close(t-2). An open long is
   reversed into the short.
7. Exits: a long goes flat on a cross down only while the trend is bullish. A
   short goes flat on a cross up only while the trend is bearish. Neither exit
   needs a bar condition. Otherwise the position is held unchanged, including
   after the trend has turned against it, until an exit or reverse entry above
   occurs. No stop-loss or profit target is used.

Implementation notes
* The EMAs are recursive over all history up to the decision date, seeded with
  the first value (ewm with adjust=False), so the class uses expanding = True.
  The signal line applies the same recursion to the MACD series.
* Each pair's state (+1, 0, -1) is rebuilt on every call by walking forward,
  starting flat, from the first day that has a 200-day average. Only days with
  an entry or exit condition can change it.
* An unchanged close is neither an up bar nor a down bar.
* If no pair's state differs from the previous day's, nothing is traded.
  Otherwise all five weights (0.2 times state) are sent. With no positions held
  (including the first decision of the backtest) the rebuilt states are sent.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FAST_SPAN = 12
SLOW_SPAN = 26
SIGNAL_SPAN = 9
SMA_FAST = 50
SMA_SLOW = 200
SLOT = 0.20


def _states(close: pd.Series) -> tuple[int, int]:
    """Position state (+1, 0, -1) on the previous day and on the latest day."""
    macd = (close.ewm(span=FAST_SPAN, adjust=False).mean()
            - close.ewm(span=SLOW_SPAN, adjust=False).mean())
    diff = macd - macd.ewm(span=SIGNAL_SPAN, adjust=False).mean()
    sma_fast = close.rolling(SMA_FAST).mean()
    sma_slow = close.rolling(SMA_SLOW).mean()

    # Comparisons with NaN are False, so nothing fires before the 200-day average exists.
    bullish = (sma_fast > sma_slow).to_numpy()
    bearish = (sma_fast < sma_slow).to_numpy()
    cross_up = ((diff > 0.0) & (diff.shift(1) <= 0.0)).to_numpy()
    cross_down = ((diff < 0.0) & (diff.shift(1) >= 0.0)).to_numpy()
    up_bar = (close.shift(1) > close.shift(2)).to_numpy()      # day t-1
    down_bar = (close.shift(1) < close.shift(2)).to_numpy()    # day t-1

    long_entry = bullish & cross_up & up_bar
    long_exit = bullish & cross_down
    short_entry = bearish & cross_down & down_bar
    short_exit = bearish & cross_up

    last = len(close) - 1
    previous = state = 0
    for i in np.flatnonzero(long_entry | long_exit | short_entry | short_exit):
        if long_entry[i]:
            new_state = 1
        elif short_entry[i]:
            new_state = -1
        elif (long_exit[i] and state == 1) or (short_exit[i] and state == -1):
            new_state = 0
        else:
            new_state = state
        state = new_state
        if i < last:
            previous = state
    return previous, state


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "GBP_USD", "AUD_USD", "USD_JPY", "USD_CAD"]
    rebalance = "D"
    lookback = SMA_SLOW + 1
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        states = {pair: _states(prices[pair]) for pair in self.universe}
        changed = any(previous != current for previous, current in states.values())
        if not changed and ctx.holdings:
            return None
        return {pair: SLOT * current for pair, (_, current) in states.items()}
