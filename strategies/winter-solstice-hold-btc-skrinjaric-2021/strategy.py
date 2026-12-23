"""Winter solstice hold on Bitcoin (21 December to 19 March).

Paper: Skrinjaric, T., Marasovic, B. and Sego, B. (2021), "Does the Croatian
Stock Market Have Seasonal Affective Disorder?", Journal of Risk and Financial
Management 14(2), 89. doi:10.3390/jrfm14020089

Rules (meta.json "rules"):
1. Use BTC-USD on the 24/7 UTC calendar, with a daily decision.
2. On each date, if the calendar date falls from 21 December through
   31 December, or from 1 January through 19 March (inclusive), the target
   weight is +1.0 in BTC-USD.
3. On all other dates the target weight is 0 (cash, no interest).
4. No leverage and no shorting. The strategy is expected to be out of the
   market about 75% of the time.
5. Positions change only at the window boundaries. Trades execute at the next
   session's close, per the engine.

Implementation notes
* The window test uses the calendar date (month, day) of the decision date
  ctx.date, which is a UTC day on the crypto calendar. Leap years make no
  difference because the rule is purely date based.
* The decision is taken on date t and executes at the close of the next session,
  as the engine defines: the 21 December decision buys at the 22 December
  close, and the 20 March decision (first date outside the window) sells at the
  21 March close.
* Rule 5: on dates where the target matches the current position (read from
  ctx.holdings), the strategy returns None, so nothing is traded and the
  position is not rebalanced. It trades only when the target differs from the
  holding, i.e. at the window boundaries (or at the first decision if needed).
* The engine's forced first decision falls before 21 December 2017, outside the
  window, so the strategy starts flat.
* Only the decision date is used, so lookback is minimal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
WEIGHT_IN = 1.0
START_MONTH, START_DAY = 12, 21  # window opens 21 December (inclusive)
END_MONTH, END_DAY = 3, 19       # window closes 19 March (inclusive)


def in_window(date: pd.Timestamp) -> bool:
    """True if the calendar date lies in 21 Dec - 31 Dec or 1 Jan - 19 Mar."""
    month, day = date.month, date.day
    if month == START_MONTH and day >= START_DAY:
        return True
    if month < END_MONTH:
        return True
    return month == END_MONTH and day <= END_DAY


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 2

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target_in = in_window(ctx.date)
        held = ctx.holdings.get(TICKER, 0.0) > 0.0
        if target_in == held:
            return None
        return {TICKER: WEIGHT_IN if target_in else 0.0}
