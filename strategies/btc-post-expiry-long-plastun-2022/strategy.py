"""Bitcoin day-after-expiration long.

Paper: Plastun, A., Khomutenko, L. and Bashlai, S. (2022), "Is There Any
Witching in the Cryptocurrency Market?", Journal of Risk and Financial
Management 15, 92. doi:10.3390/jrfm15020092

Rules (meta.json "rules"):
1. Trade only Bitcoin (BTC-USD), using daily closes on the 24/7 calendar, where
   each UTC calendar day is one session.
2. In every calendar month, the expiration day E is the last Friday of the
   month, the standard expiry of CME Bitcoin futures (our choice). It is not
   moved for holidays (our choice).
3. Hold a long position of 100% of NAV (our choice of size) over the single
   calendar day after E, a Saturday: buy at the close of E, which for a
   round-the-clock market is the start of the next day. Because orders fill at
   the next session's close, the code sets the weight to +1.0 on the decision
   date whose next calendar day is E (the Thursday before the last Friday).
4. Sell at the close of the day after E. On every other decision date the target
   weight is 0, so the portfolio is in cash for all days except about 12 a year.

Implementation notes
* The order decided on the Thursday fills at the close of E. The zero target
  decided on E fills at the close of E+1, so the position is held for one day.
* E is worked out from the calendar date alone (the day after the decision date),
  not from the price index. A Friday is the last of its month when the date seven
  days later falls in another month. This also covers an E on the last day of a
  month or year: the held day is then the 1st of the next month.
* An explicit target is returned every day. No price history is needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
FRIDAY = 4
POSITION = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        next_day = ctx.date + pd.Timedelta(days=1)
        week_later = next_day + pd.Timedelta(days=7)
        is_expiry_next = next_day.day_of_week == FRIDAY and week_later.month != next_day.month
        return {TICKER: POSITION if is_expiry_next else 0.0}
