"""S&P 500 futures: 5/10-day moving-average shock breakout with a 4% band.

Paper: Goulet, M. (2004), "Gauging the Success of Technical Trading Strategies
in the S&P 500 Index Futures Market", M.Sc. thesis, Université de Montréal.
http://hdl.handle.net/1866/249

Rules (meta.json "rules"):
1. Trade the front-month S&P 500 future (ES=F). Decide every session (D) using
   its back-adjusted daily closes up to and including that day.
2. Each session, compute a fast average (mean of the last 5 closes, today
   included) and a slow average (mean of the last 10 closes, today included).
   No signal is possible until at least 10 closes exist.
3. Long signal: if the fast average is strictly greater than 1.04 times the slow
   average, the position becomes long.
4. Short signal: if the fast average is strictly less than 0.96 times the slow
   average, the position becomes short.
5. On all other sessions keep the previous position. The position is the
   direction of the most recent signal in all the price history available so far
   (expanding window), and it is flat (cash) if there has been no signal yet.
   Signals are expected to be very rare, so the same position can last for years.
6. Act on each signal at once: there is no confirmation delay, no fixed or
   minimum holding period, and no stop-loss or other filter.
7. Position size: a long position is a weight of +1.0 and a short position a
   weight of -1.0 (futures notional equal to 100% of NAV, our choice); flat is a
   weight of 0.

Implementation notes
* expanding = True: every decision sees the whole ES=F history, so the position
  is rebuilt from it each time and no state is kept between calls.
* NaN closes are dropped before the rolling means.
* The target weight is returned every session (not None), which keeps exposure
  at a constant 100% of NAV, long or short.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "ES=F"
FAST = 5
SLOW = 10
UPPER_BAND = 1.04
LOWER_BAND = 0.96
SIZE = 1.0


class Strategy(BaseStrategy):
    universe = ["ES=F"]
    rebalance = "D"
    lookback = SLOW
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].dropna()
        fast = close.rolling(FAST).mean().to_numpy()
        slow = close.rolling(SLOW).mean().to_numpy()
        # NaN averages (fewer than SLOW closes) compare False, so give no signal.
        long_signal = (fast > UPPER_BAND * slow) & ~np.isnan(slow)
        short_signal = (fast < LOWER_BAND * slow) & ~np.isnan(slow)
        signal = np.where(long_signal, SIZE, np.where(short_signal, -SIZE, 0.0))
        fired = signal[signal != 0.0]
        position = float(fired[-1]) if fired.size else 0.0
        return {TICKER: position}
