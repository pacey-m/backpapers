"""S&P 500 hourly pivot-price crossover.

Paper: Arnal, A. F. and Patrick, E. A. (2015), "Risks and Rewards of Trading
Futures", Digital WPI (Major Qualifying Project).
https://digitalcommons.wpi.edu/mqp-all/1423

Rules (meta.json "rules"):
1. Trade SPY on 60-minute bars of the regular session (09:30-16:00 US Eastern;
   bars end at 10:30, 11:30, 12:30, 13:30, 14:30, 15:30 and the close, so the
   last bar is half an hour). Decide at the end of every bar: 10:30, 11:30,
   12:30, 13:30, 14:30, 15:30 and the close (our choice of session and bar
   boundaries). Orders fill one minute later, and a decision at the close fills
   at the next open.
2. For the bar just ended, compute the pivot level P = (H + L + 2 x O) / 4 from
   the 6 completed 60-minute bars before it (our choice: 6 bars, slightly less
   than one session, not including the bar just ended). H is the highest high of
   those bars, L the lowest low and O the open of the oldest of them. The window
   runs across session boundaries.
3. Buy signal: the close of the bar just ended is above its P, and the close of
   the previous bar was at or below the previous bar's P (computed the same way
   from the 6 bars before that bar). Set the SPY weight to +1.0, closing any
   short.
4. Sell signal: the close of the bar just ended is below its P, and the close of
   the previous bar was at or above the previous bar's P. Set the SPY weight to
   -1.0, closing any long.
5. Without a new signal, leave the position unchanged, including overnight and
   over weekends. The position is one unit of full notional (100% of NAV,
   matching at most one contract on the paper's account); hold cash until the
   first signal. After that the strategy is expected to be always long or short.
6. Use no stop-loss or profit target: the authors use both but do not report
   their values (our choice to leave them out).

Implementation notes
* The "bar just ended" is the last completed bar in ``prices``; at the "close"
  decision that is the final bar of the session (15:30-16:00 on a full day).
* Eight bars are needed: the bar just ended (t), P_t from bars t-6..t-1 and
  P_(t-1) from bars t-7..t-2.
* On early-close days the window simply counts the bars that exist; clock
  decision times after the early close are skipped by the engine.
* A close exactly equal to P is not a signal. A crossover in the direction
  already held (possible after a close equal to P) sets the same target again.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SPY"
PIVOT_BARS = 6
BARS_NEEDED = PIVOT_BARS + 2
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


def pivot(opens: np.ndarray, highs: np.ndarray, lows: np.ndarray, end: int) -> float:
    """Pivot level for the bar at position ``end``, from the PIVOT_BARS bars before it."""
    start = end - PIVOT_BARS
    return float((highs[start:end].max() + lows[start:end].min() + 2.0 * opens[start]) / 4.0)


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "I"
    decision_times = ["10:30", "11:30", "12:30", "13:30", "14:30", "15:30", "close"]
    bar = "60Min"
    fields = ["open", "high", "low", "close"]
    lookback = BARS_NEEDED

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < BARS_NEEDED:
            return None

        opens = prices["open"][TICKER].to_numpy()
        highs = prices["high"][TICKER].to_numpy()
        lows = prices["low"][TICKER].to_numpy()
        closes = prices["close"][TICKER].to_numpy()

        current = len(closes) - 1
        previous = current - 1
        level = pivot(opens, highs, lows, current)
        previous_level = pivot(opens, highs, lows, previous)

        # Comparisons with a missing value are False, so it never gives a signal.
        if closes[current] > level and closes[previous] <= previous_level:
            return {TICKER: LONG_WEIGHT}
        if closes[current] < level and closes[previous] >= previous_level:
            return {TICKER: SHORT_WEIGHT}
        return None
