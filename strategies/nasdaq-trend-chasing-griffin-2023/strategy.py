"""Next-day trend chasing on the Nasdaq (QQQ).

Paper: Griffin, J. M. and Harris, J. H. (2023), "Investor behavior over the rise
and fall of Nasdaq". doi:10.57912/23890632

Rules (meta.json "rules"):
1. Trade only QQQ. Make one decision each NYSE session, one minute before the
   close (decision time "close-1"), so that the order fills at that session's
   close ("close-1" plus one minute).
2. Signal: the return of QQQ from the previous session's closing price to the
   latest price available at the decision time today.
3. If the signal is positive, set the target weight of QQQ to +1.0 (long 100% of
   NAV).
4. If the signal is negative, set the target weight of QQQ to -1.0 (short 100%
   of NAV).
5. If the signal is exactly zero, or there is no previous session's close or no
   price today, make no change to the current position.
6. Each position is held until the next session's decision, when the rule is
   applied again. The rule is expected to be short on somewhat under half of all
   sessions.

Implementation notes
* Bars are 1-minute bars. The latest price is the last bar of the decision
  date's session completed by the decision time. The previous session's close is
  the last bar in the window dated before the decision date. Both come from the
  same adjusted series.
* The sign of the return is found by comparing the two prices directly.
* The target weight is returned on every decision with a non-zero signal, even
  when it matches the current side, so the position is reset to 100% of NAV.
* lookback = 500 one-minute bars: more than a full session (390 bars), so the
  window always reaches back to the previous session's close.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "QQQ"
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["QQQ"]
    rebalance = "I"
    lookback = 500
    decision_times = ["close-1"]
    bar = "1Min"
    fields = ["close"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        close = prices[TICKER].dropna()
        session = ctx.date.date()
        bar_dates = close.index.date
        current = close[bar_dates == session]
        previous = close[bar_dates < session]
        if current.empty or previous.empty:
            return None
        latest = float(current.iloc[-1])
        prior_close = float(previous.iloc[-1])
        if latest > prior_close:
            return {TICKER: WEIGHT}
        if latest < prior_close:
            return {TICKER: -WEIGHT}
        return None
