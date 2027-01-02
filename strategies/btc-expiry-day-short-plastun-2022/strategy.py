"""Bitcoin expiration-day short.

Paper: Plastun, A., Khomutenko, L. and Bashlai, S. (2022), "Is There Any
Witching in the Cryptocurrency Market?", Journal of Risk and Financial
Management 15, 92. doi:10.3390/jrfm15020092

Rules (meta.json "rules"):
1. Trade only BTC-USD, on daily sessions that end at 24:00 UTC, every calendar
   day including weekends.
2. The expiration day is the last Friday of each calendar month (our choice;
   this follows the CME Bitcoin futures convention, with no adjustment for
   holidays), which gives 12 trades a year.
3. Sell short at the start of the expiration day: at the decision on the session
   two days before it (a Wednesday), set the BTC-USD weight to -1.0 (100% of
   NAV, our choice). The order fills at Thursday's close, which is the start of
   Friday.
4. Close the position at the end of the expiration day: on every other decision
   date, including the Thursday before expiry, set the weight to 0 (cash). The
   Thursday decision fills at Friday's close, so the strategy is out of the
   market about 97% of the time.

Implementation notes
* The signal depends only on the calendar, which is known in advance: the date
  two days after the decision date is tested for being the last Friday of its
  month (a Friday whose date seven days later falls in another month).
* No price history is used, so lookback is a single session.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

DAYS_AHEAD = 2
FRIDAY = 4
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["BTC-USD"]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target_day = ctx.date + pd.Timedelta(days=DAYS_AHEAD)
        next_week = target_day + pd.Timedelta(days=7)
        is_expiry = target_day.day_of_week == FRIDAY and next_week.month != target_day.month
        return {"BTC-USD": SHORT_WEIGHT if is_expiry else 0.0}
