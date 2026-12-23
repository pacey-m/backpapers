"""Pre-earnings-season run-up, calendar proxy on the S&P 500 future.

Paper: Johnson, T. L. and So, E. C. (2018), "Asymmetric Trading Costs Prior to
Earnings Announcements: Implications for Price Discovery and Returns",
Journal of Accounting Research. doi:10.1111/1475-679x.12189

Rules (meta.json "rules"):
1. Run daily on ES=F (front future). Weights are notional fractions of NAV.
2. Define the window per quarter as follows. It starts at the close of the last
   NYSE session of March, June, September and December. It ends at the close of
   the 15th NYSE session of the following January, April, July or October.
3. On each decision date, set the weight to +1.0 if the next session's position
   falls in the window, meaning the decision date is the quarter's last session
   of the quarter-end month or one of the first 14 sessions of the next month.
   Otherwise set the weight to 0.
4. No short positions. The strategy is flat outside the window, about 70-75% of
   sessions.

Implementation notes
* The window test uses only the calendar facts in ctx: the decision date is in
  the window if it is the last session (ctx.is_month_end) of March, June,
  September or December, or if ctx.session_of_month <= 14 in January, April,
  July or October. Sessions are counted within the calendar month.
* The trade executes at the next session's close (EXEC_LAG), so the long
  position spans the close of the first session after quarter-end to the close
  of the 15th session of the next month. This one-session lag is the engine's
  execution convention, applied to the rule as written.
* Simplest reading of "set the weight to +1.0": the position is opened at 1.0
  when the window starts and then held untouched (return None) until the window
  ends, so it drifts with the price instead of being rebalanced back to exactly
  1.0 every day. Outside the window the position is closed (0.0); on days when
  nothing changes the strategy returns None and nothing is traded.
* The signal needs no price history; lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "ES=F"
WEIGHT = 1.0
QUARTER_END_MONTHS = (3, 6, 9, 12)
QUARTER_START_MONTHS = (1, 4, 7, 10)
LAST_WINDOW_DECISION_SESSION = 14


def in_window(ctx: Context) -> bool:
    month = ctx.date.month
    if month in QUARTER_END_MONTHS and ctx.is_month_end:
        return True
    if month in QUARTER_START_MONTHS and ctx.session_of_month <= LAST_WINDOW_DECISION_SESSION:
        return True
    return False


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        held = ctx.holdings.get(TICKER, 0.0) != 0.0
        if in_window(ctx):
            return None if held else {TICKER: WEIGHT}
        return {TICKER: 0.0} if held else None
