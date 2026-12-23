"""Valuation seasonality timing: long SPY from mid-December to mid-July.

Paper: Chen, Z. and Jindra, J. (2010), "A Valuation Study of Stock Market
Seasonality and the Size Effect", The Journal of Portfolio Management 36(3), 78.
doi:10.3905/jpm.2010.36.3.078

Rules (meta.json "rules"):
1. Each session, take the calendar date of the decision day.
2. If the date falls from 15 December through 31 December, or from 1 January
   through 15 July (inclusive), set the SPY weight to 1.0.
3. Otherwise, from 16 July through 14 December, set the SPY weight to 0 and
   hold cash.
4. Rebalance daily. The new weight is only changed when the in-window status
   changes, so there is no trading in between.
5. The strategy is out of the market about 5 of 12 months, roughly 41% of the
   time.

Implementation notes
* The window test uses ctx.date (the decision session). The trade executes at
  the next session's close, per the engine.
* Rule 4: the current position is read from ctx.holdings. If the desired
  in/out status already matches the held position, ``None`` is returned so
  nothing is traded; otherwise the target weight (1.0 or 0.0) is sent.
* Prices are not needed for the signal; lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SPY"
LONG_WEIGHT = 1.0
DEC_START_DAY = 15   # in the market from 15 December
JUL_END_DAY = 15     # through 15 July inclusive


def _in_window(date: pd.Timestamp) -> bool:
    month, day = date.month, date.day
    if month == 12:
        return day >= DEC_START_DAY
    if 1 <= month <= 6:
        return True
    if month == 7:
        return day <= JUL_END_DAY
    return False


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        want_long = _in_window(ctx.date)
        is_long = ctx.holdings.get(TICKER, 0.0) > 0.0
        if want_long == is_long:
            return None
        return {TICKER: LONG_WEIGHT if want_long else 0.0}
