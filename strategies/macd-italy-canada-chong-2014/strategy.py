"""MACD zero-line crossover on Italian and Canadian equities, ten-day holding.

Paper: Chong, T. T.-L., Ng, W.-K. and Liew, V. K.-S. (2014), "Revisiting the
Performance of MACD and RSI Oscillators", Journal of Risk and Financial
Management 7, 1-12. doi:10.3390/jrfm7010001

Rules (meta.json "rules"):
1. Trade two markets independently: EWI (Italy) and EWC (Canada). Each has a
   fixed slice of 50% of NAV (the equal split is our choice).
2. On each session and for each ETF, compute MACD as the 12-session exponential
   moving average of daily closes minus the 26-session exponential moving
   average. Each average is updated as
   EMA_t = EMA_(t-1) + 2/(N+1) * (close_t - EMA_(t-1)), started at the first
   available close (our choice), using all history up to the decision date.
3. A buy signal occurs on session t if MACD was at or below zero on t-1 and is
   above zero on t. A sell signal occurs if MACD was at or above zero on t-1 and
   is below zero on t. No signal line, filter or stop is used. Crossings within
   the first 26 observations are disregarded (our choice).
4. After an accepted signal on session t, ignore every further signal of either
   direction in that market on sessions t+1 to t+10. The next signal that can be
   accepted is on session t+11 or later. The count is kept separately for each
   ETF.
5. An accepted buy signal sets that ETF's target weight to +0.5, and an accepted
   sell signal sets it to -0.5 (short). The target is kept on sessions t to t+9
   and returns to 0 at the decision on session t+10, so the position is held for
   ten sessions. Without an active signal the slice stays in cash, which is
   expected for roughly three quarters of the time in each market.
6. Decide daily after the close. Change the portfolio only on sessions where at
   least one ETF's target differs from the previous session's target; on all
   other sessions return 'no change' (our choice).

Implementation notes
* ``expanding = True``: the averages and the sequence of accepted signals use
  every close since the history begins. Nothing is kept between calls; the
  signal history is rebuilt on each decision.
* ``ewm(span=N, adjust=False)`` is the recursion of rule 2.
* Sessions are counted as rows of each ETF's non-missing closes.
* Disregarded crossings (rule 3) and ignored ones (rule 4) do not start a new
  ten-session lockout.
* When either target changes, both ETFs are set to their current targets.
* Rule 6 is applied to every decision, including the engine's forced first one:
  a signal already active then is not entered until a target next changes.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FAST_SPAN = 12
SLOW_SPAN = 26
WARMUP_OBS = 26   # crossings within the first 26 observations are disregarded
HOLD = 10         # sessions t to t+9 carry the target
LOCKOUT = 10      # signals on sessions t+1 to t+10 are ignored
SLICE = 0.5


def _states(close: pd.Series) -> np.ndarray:
    """Target direction (+1, -1 or 0) on every session of ``close``."""
    fast = close.ewm(span=FAST_SPAN, adjust=False).mean()
    slow = close.ewm(span=SLOW_SPAN, adjust=False).mean()
    macd = (fast - slow).to_numpy()
    previous, current = macd[:-1], macd[1:]
    buy = (previous <= 0.0) & (current > 0.0)
    sell = (previous >= 0.0) & (current < 0.0)
    signal = np.zeros(len(macd))
    signal[1:] = np.where(buy, 1.0, np.where(sell, -1.0, 0.0))

    state = np.zeros(len(macd))
    accepted: int | None = None
    for i in np.flatnonzero(signal):
        if i < WARMUP_OBS:
            continue
        if accepted is not None and i - accepted <= LOCKOUT:
            continue
        state[i:i + HOLD] = signal[i]
        accepted = int(i)
    return state


class Strategy(BaseStrategy):
    universe = ["EWI", "EWC"]
    rebalance = "D"
    lookback = 60
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        targets: dict[str, float] = {}
        changed = False
        for ticker in self.universe:
            state = _states(prices[ticker].dropna())
            today = float(state[-1]) if len(state) > 0 else 0.0
            yesterday = float(state[-2]) if len(state) > 1 else 0.0
            targets[ticker] = SLICE * today
            changed = changed or today != yesterday
        return targets if changed else None
