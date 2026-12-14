"""QQQ overnight return capture (buy at the close, sell at the next open).

Paper: Delgado, J. E. (2026), "The Overnight Effect Does Not Survive The
Sequential Test: Evidence From Development, Validation, And Out-Of-Sample
Evaluation In U.S. Futures And ETFs", SSRN. doi:10.2139/ssrn.7761659

Rules (meta.json "rules"):
1. Universe: QQQ only, using 1-minute data aggregated as needed. Decisions occur
   on every US trading day at two fixed times (US Eastern).
2. Entry decision at 'close-1' (15:59): set the target weight of QQQ to +1.0
   (100% of NAV, long only). The order fills about one minute later, at the close.
3. Exit decision at 09:30 on the next session: set the QQQ weight to 0. The
   order fills at about the first minute after the open.
4. Between the exit and the next entry (regular hours) hold only cash, which
   earns nothing. Never use leverage or short positions.
5. Repeat every trading day, including Fridays, so the weekend gap is included
   in Friday-to-Monday overnight holds.

Implementation notes
* decision_times = ["09:31", "close-1"]. The engine accepts decision times from
  09:31 onward only, so the exit decision is at 09:31, the earliest allowed time
  (it fills at the price of the minute ending 09:32, i.e. about the first
  minutes after the open). "close-1" is used instead of "15:59" so the entry
  also fires (at the close) on early-close days.
* The two decisions are told apart by the clock: a decision before 12:00 is the
  morning exit, anything later is the close-1 entry (an early close's close-1 is
  12:59, still after noon).
* At the exit decision, if QQQ is not held (e.g. the first day), nothing is
  traded (return None). The entry always sets the weight to exactly 1.0.
* Prices are not needed for the signal; lookback is a small positive number.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "QQQ"
LONG_WEIGHT = 1.0
NOON_MINUTES = 12 * 60


class Strategy(BaseStrategy):
    universe = ["QQQ"]
    rebalance = "I"
    decision_times = ["09:31", "close-1"]
    bar = "1Min"
    fields = ["close"]
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if ctx.time is None:
            return None
        minute_of_day = ctx.time.hour * 60 + ctx.time.minute
        if minute_of_day < NOON_MINUTES:
            # Morning exit: go flat if holding anything.
            if ctx.holdings.get(TICKER, 0.0) != 0.0:
                return {TICKER: 0.0}
            return None
        # close-1 entry: hold 100% of NAV overnight.
        return {TICKER: LONG_WEIGHT}
