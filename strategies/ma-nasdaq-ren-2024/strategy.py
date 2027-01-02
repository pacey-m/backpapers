"""NASDAQ 5-day moving average long-short rule.

Paper: Ren Luh-Yu and Peter Ren (2024), "Normality of the T-tests for Buy and
Sell Days from Moving Average Trading Rules on the NASDAQ", Journal of Modern
Applied Statistical Methods 23(1). doi:10.56801/jmasm.v23.i1.14

Rules (meta.json "rules"):
1. Each session, after the close, take the NASDAQ Composite (^IXIC) closing
   price and the simple average of its last 5 daily closes, including today's.
   This is the paper's MA(1,5,0) rule: short length 1, long length 5, no band.
2. The day is a Buy day if today's close is greater than or equal to the 5-day
   average. Otherwise it is a Sell day.
3. On a Buy day, target +100% of NAV in ONEQ. On a Sell day, target -100% of NAV
   in ONEQ (short) (our choice: the paper labels days and states no positions).
   ^IXIC always has weight 0.
4. The decision is made every session and filled at the next session's close.
   The position is held until the signal changes (our choice: the paper assigns
   each day's own return to that day's label).

Implementation notes
* The average uses the last 5 non-missing ^IXIC closes. With fewer than 5,
  nothing is held. If today's ^IXIC close is missing, nothing changes.
* "Held until the signal changes" is read as: while ONEQ is already held on the
  side the signal asks for, return None. The position is not reset to exactly
  +100% or -100% each day and drifts with the price. A trade is sent only to
  open the position or to flip it.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "^IXIC"
TRADED = "ONEQ"
MA_DAYS = 5
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["^IXIC", "ONEQ"]
    rebalance = "D"
    lookback = 10

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        index_close = prices[SIGNAL]
        if pd.isna(index_close.iloc[-1]):
            return None

        closes = index_close.dropna()
        if len(closes) < MA_DAYS:
            return {}

        average = float(closes.iloc[-MA_DAYS:].mean())
        target = LONG_WEIGHT if float(closes.iloc[-1]) >= average else SHORT_WEIGHT

        if ctx.holdings.get(TRADED, 0.0) * target > 0.0:
            return None
        return {TRADED: target}
