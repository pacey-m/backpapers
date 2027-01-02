"""S&P 500 futures: 10-day range breakout with a 3% band and 5-day lock.

Paper: Goulet, M. (2004), "Gauging the Success of Technical Trading Strategies in
the S&P 500 Index Futures Market", M.Sc. thesis, Université de Montréal
(Papyrus institutional repository). http://hdl.handle.net/1866/249

Rules (meta.json "rules"):
1. Trade only the E-mini S&P 500 future (ES=F). Check the rule at every daily
   close. This is the paper's rule 977: a trading range break with a 10-day
   range, a 3% band, no signal delay and a 5-day fixed holding period.
2. Compute the signal on a roll-adjusted price series spliced from returns: each
   day's return is that of one contract against its own previous close, and these
   returns are chained into an artificial price series, so that the price gap
   between two contracts at a roll never creates or hides a breakout. The
   engine's back-adjusted ES=F closes are such a series; use them, and use only
   ratios between them.
3. On each session t, take the highest and the lowest value of that series over
   the 10 sessions before t, not including t. No signal is possible until 10
   earlier closes exist.
4. Buy signal: the series' close on t is strictly above 1.03 times that
   10-session high. The target position becomes long.
5. Sell signal: the series' close on t is strictly below 0.97 times that
   10-session low. The target position becomes short.
6. When a signal changes the position on session d, ignore all signals on
   sessions d+1 to d+4; signals count again from session d+5 (the exact session
   count is our choice). A signal in the same direction as the current position
   changes nothing and does not restart the lock (our choice).
7. Without a new opposite signal, keep the current position, also after the 5
   sessions have passed. Before the first signal in the price history the
   position is flat. Replay the rule over all history available up to the
   decision date to find the current position.
8. Long means a notional weight of +1.0 and short means -1.0 of NAV (the 100%
   size is our choice). After the first signal the strategy is therefore always
   long or short. Trade only when the position changes.

Implementation notes
* ``expanding = True``: the state machine is replayed from the first price on
  every call, so no state is kept between calls.
* The lock is counted in sessions from the signal session d, not from the fill
  (which is at the next session's close).
* A trade is sent when the side held differs from the replayed side (including
  the first decision of the backtest). Otherwise the result is None (no change),
  so the position drifts with its price.
* One exception, forced by the engine's limit on gross exposure: if a held
  position has drifted beyond 2.0 of NAV (possible for a long-lived short in a
  rising market), it is reset to its rule size of +1.0 or -1.0.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "ES=F"
RANGE_SESSIONS = 10
BAND = 0.03
HOLD_SESSIONS = 5
SIZE = 1.0
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = ["ES=F"]
    rebalance = "D"
    lookback = RANGE_SESSIONS + 1
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        side = self._replay(prices[TICKER].dropna())
        held = ctx.holdings.get(TICKER, 0.0)
        if np.sign(held) == side and abs(held) <= MAX_GROSS:
            return None
        return {TICKER: side * SIZE}

    def _replay(self, series: pd.Series) -> int:
        """Side held after the last close: +1 long, -1 short, 0 before any signal."""
        close = series.to_numpy()
        high = series.rolling(RANGE_SESSIONS).max().shift(1).to_numpy()
        low = series.rolling(RANGE_SESSIONS).min().shift(1).to_numpy()
        signal = np.where(close > (1.0 + BAND) * high, 1, np.where(close < (1.0 - BAND) * low, -1, 0))

        side = 0
        changed_at = -HOLD_SESSIONS
        for i in np.flatnonzero(signal):
            if i - changed_at < HOLD_SESSIONS or signal[i] == side:
                continue
            side = int(signal[i])
            changed_at = i
        return side
