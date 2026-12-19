"""Turn-of-the-month effect on Bitcoin (from KSE-100 calendar anomalies).

Paper: Shahid, M. N. and Sattar, A. S. (2017), "Behavior of Calendar Anomalies,
Market Conditions and Adaptive Market Hypothesis: Evidence from Pakistan Stock
Exchange", Pakistan Journal of Commerce and Social Sciences 11(2), 471-504.

Rules (meta.json "rules"):
1. Universe: BTC-USD only, on the 24/7 UTC calendar. Rebalance daily.
2. Turn-of-month window, as defined in the paper: the last calendar day of a
   month plus the first three calendar days of the next month, four daily
   returns in total.
3. On each decision date d, set the target weight of BTC-USD to 1.0 if d is the
   second-to-last calendar day of the month, the last calendar day of the
   month, day 1 or day 2 of the month. Otherwise set the weight to 0.
4. Because trades fill at the next session close, this holds Bitcoin over the
   daily returns of the last calendar day and of days 1, 2 and 3.
5. Cash earns nothing. No leverage and no shorts. Expected exposure is roughly
   13% of days.

Implementation notes
* The calendar day comes from the decision date (a UTC session date): the
  window days are {days_in_month - 1, days_in_month, 1, 2}. Months have at
  least 28 days, so windows never overlap.
* The target is 1.0 inside the window and 0 outside it. When the current
  position already matches the target state (held inside the window, flat
  outside it), the strategy returns None so the position is kept without being
  re-sized to exactly 1.0 every day (which would only add trading costs); this
  gives the same exposure the rules describe.
* Prices are not used for the signal; lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
WEIGHT_IN = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        day = int(ctx.date.day)
        month_len = int(ctx.date.days_in_month)
        in_window = day in (month_len - 1, month_len, 1, 2)
        held = ctx.holdings.get(TICKER, 0.0) != 0.0

        if in_window:
            return None if held else {TICKER: WEIGHT_IN}
        return {TICKER: 0.0} if held else None
