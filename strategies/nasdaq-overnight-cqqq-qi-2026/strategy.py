"""Nasdaq day return to China tech overnight return.

Paper: Qi, X. (2026), "Overnight or Intraday? Transmission Channels of Nasdaq
Shocks to China's Tech Sector", Frontiers in Business Economics and Management.
doi:10.54097/zs6g2f45

Rules (meta.json "rules"):
1. Decision 1 at 'close-1' (15:59 New York) on each US session: compute QQQ's
   return from the previous session's close to the 15:59 price.
2. If that return is greater than 0, set CQQQ weight to +1.0. If it is less
   than 0, set CQQQ weight to -1.0. The QQQ weight is always 0. The order fills
   at the close.
3. Decision 2 at 09:35 the next session: set CQQQ weight to 0, which exits the
   overnight position.
4. Stay flat during the rest of the day. Expect about 100% of nights to be
   invested, about half long and half short, with no intraday exposure.
5. Use 1-minute data. Decision times are 09:35 and 15:59 US Eastern.

Implementation notes
* decision_times = ["09:35", "close-1"]. "close-1" is 15:59 on normal days and
  one minute before an early close, so the rule also works on half-days; the
  trade fills at the close either way.
* The "15:59 price" is the close of the last completed 1-minute bar (ending at
  15:59). The previous session's close is the close of the last bar dated
  before today in the window.
* If there is no previous session in the window (first session) or no QQQ
  price today, the strategy goes flat. A QQQ return of exactly 0 means flat.
* At 09:35 the CQQQ position (if any) is closed using the minute after the
  09:35 bar; if nothing is held, the method returns None (no trade).
* lookback = 800 one-minute bars, enough to contain all of today's bars up to
  15:59 plus the end of the previous session.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "QQQ"
TRADED = "CQQQ"
WEIGHT = 1.0
MORNING_CUTOFF_MIN = 12 * 60  # decisions before noon are the 09:35 exit


class Strategy(BaseStrategy):
    universe = ["QQQ", "CQQQ"]
    rebalance = "I"
    lookback = 800
    decision_times = ["09:35", "close-1"]
    bar = "1Min"
    fields = ["close"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        t = ctx.time
        if t is not None and t.hour * 60 + t.minute < MORNING_CUTOFF_MIN:
            # Decision 2: exit the overnight position.
            if TRADED in ctx.holdings:
                return {SIGNAL: 0.0, TRADED: 0.0}
            return None

        # Decision 1: overnight position from QQQ's previous-close-to-now return.
        qqq = prices[SIGNAL].dropna()
        if qqq.empty or t is None:
            return {SIGNAL: 0.0, TRADED: 0.0}
        today = t.date()
        dates = pd.Series(qqq.index.date, index=qqq.index)
        today_mask = (dates == today).to_numpy()
        prev_mask = (dates < today).to_numpy()
        if not today_mask.any() or not prev_mask.any():
            return {SIGNAL: 0.0, TRADED: 0.0}

        prev_close = float(qqq[prev_mask].iloc[-1])
        now = float(qqq[today_mask].iloc[-1])
        if prev_close <= 0.0:
            return {SIGNAL: 0.0, TRADED: 0.0}
        ret = now / prev_close - 1.0

        if ret > 0.0:
            w = WEIGHT
        elif ret < 0.0:
            w = -WEIGHT
        else:
            w = 0.0
        return {SIGNAL: 0.0, TRADED: float(w)}
