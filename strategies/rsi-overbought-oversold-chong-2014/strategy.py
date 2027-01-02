"""RSI 30/70 reversal on the Dow, ten-day holding.

Paper: Chong, T. T.-L., Ng, W.-K. and Liew, V. K.-S. (2014), "Revisiting the
Performance of MACD and RSI Oscillators", Journal of Risk and Financial
Management 7(1), 1-12. doi:10.3390/jrfm7010001

Rules (meta.json "rules"):
1. Trade only DIA. Once per session, using all daily adjusted closes available up
   to and including that session, update the signal.
2. Compute the 14-session RSI as 100 times the sum of the positive one-session
   price changes over the last 14 changes, divided by the sum of the absolute
   values of those 14 changes. These are plain rolling sums, not Wilder's
   exponential smoothing.
3. A buy signal occurs on session t if RSI was at or below 30 on t-1 and is above
   30 on t (a recovery out of the oversold zone). A sell signal occurs if RSI was
   at or above 70 on t-1 and is below 70 on t (a fall back out of the overbought
   zone).
4. Process signals in date order from the start of the history. After an accepted
   signal on session s, ignore every buy or sell signal on sessions s+1 through
   s+10. The next signal that can be accepted is on session s+11 or later.
5. For an accepted signal on session s, the target weight on decision sessions s
   through s+9 is +1.0 for a buy and -1.0 for a sell (100% of NAV, our choice).
   Orders fill at the next close, so the position is held for ten sessions, from
   the close of s+1 to the close of s+11.
6. On all other sessions, including s+10, the target weight is 0 and the capital
   stays in cash. The strategy is expected to be out of the market roughly 60% of
   the time.

Implementation notes
* expanding = True: the list of accepted signals is rebuilt from the whole history
  on every call, so no state is stored.
* Sessions are the rows of the DIA series after dropping missing closes.
* If the 14 changes are all zero, RSI is undefined (NaN) and no signal can occur
  on that session or the next.
* A trade is sent only to enter, exit or change direction. While the position
  already has the target sign, the method returns None, so the +/-1.0 weight is
  set at entry and then drifts with the price (no daily re-trading).
* lookback = 16 closes: the 15 changes needed for RSI on both t-1 and t.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "DIA"
RSI_WINDOW = 14
OVERSOLD = 30.0
OVERBOUGHT = 70.0
HOLD_SESSIONS = 10
POSITION = 1.0


class Strategy(BaseStrategy):
    universe = ["DIA"]
    rebalance = "D"
    lookback = RSI_WINDOW + 2
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target = self._target(prices[TICKER].dropna())
        held = ctx.holdings.get(TICKER, 0.0)
        if target == 0.0:
            return {TICKER: 0.0} if held != 0.0 else None
        if held * target > 0.0:
            return None
        return {TICKER: target}

    def _target(self, close: pd.Series) -> float:
        """Target weight on the last session of ``close``."""
        change = close.diff()
        gains = change.clip(lower=0.0).rolling(RSI_WINDOW).sum()
        total = change.abs().rolling(RSI_WINDOW).sum()
        rsi = 100.0 * gains / total.where(total > 0.0)
        previous = rsi.shift(1)

        buy = ((previous <= OVERSOLD) & (rsi > OVERSOLD)).to_numpy()
        sell = ((previous >= OVERBOUGHT) & (rsi < OVERBOUGHT)).to_numpy()
        signal = np.where(buy, 1, np.where(sell, -1, 0))

        accepted = None
        for session in np.flatnonzero(signal):
            if accepted is None or session > accepted + HOLD_SESSIONS:
                accepted = int(session)

        if accepted is None or len(close) - 1 - accepted >= HOLD_SESSIONS:
            return 0.0
        return float(signal[accepted]) * POSITION
