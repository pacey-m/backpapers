"""Day-of-the-week long Friday / short Monday on Indian equities (INDA).

Paper: Patel, R. J. and Patel, M. (2012), "An Econometric Analysis of Bombay
Stock Exchange: Annual Returns Analysis, Day-of-The-Week Effect and Volatility
of Returns", SSRN Electronic Journal (SSRN 2677054).

Rules (meta.json "rules"):
1. Use INDA daily adjusted closes. Decisions are taken at each daily close and
   trades fill at the next session's close, so the weight set on day t earns
   the return of day t+1.
2. On a Thursday close (or the last session before a Friday), set the INDA
   weight to +1.0, so the position earns the Friday return.
3. On a Friday close (or the last session before a Monday), set the INDA
   weight to -1.0, so the position earns the Monday return.
4. On Monday, Tuesday and Wednesday closes, set the weight to 0 (flat, cash
   earns nothing).
5. If a Friday or Monday is a holiday, use the session's actual weekday: the
   weight depends on the weekday of the next session. Next session is Friday
   gives +1.0. Next session is Monday gives -1.0. Otherwise 0.
6. The position is flat on 3 of 5 sessions and net-neutral over a week. Each
   week trades up to about four times.

Implementation notes
* The weight returned on decision date t is set from the weekday of the
  session after t, exactly as the rules state. The engine executes at the
  close of t + EXEC_LAG; the rules' timing statement (rule 1) is taken as
  given and the code does not shift the signal to compensate.
* The next session is not in ``prices`` (it ends at t), so it is inferred:
  - if ``ctx.is_week_end`` (t is the last session of its week), the next
    session is taken to be the following Monday. This handles a Friday
    holiday (Thursday is then the week's last session, so Thursday gets -1.0).
    A Monday holiday cannot be detected from the context, so the next session
    is still assumed to be Monday (simplest reading);
  - otherwise the next session is the next weekday after t, unless t is the
    last session of its month while that weekday is still in the same month
    (a holiday), in which case it is the first weekday of the next month.
  Mid-week holidays that are not month-end (e.g. Thanksgiving Thursday) are
  not detected; the next weekday is used.
* Explicit weights are returned every day (+1, -1 or 0); the signal changes
  most days anyway.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "INDA"
LONG_WEIGHT = 1.0    # next session is a Friday
SHORT_WEIGHT = -1.0  # next session is a Monday
MONDAY = 0
FRIDAY = 4


def _next_weekday(day: pd.Timestamp) -> pd.Timestamp:
    nxt = day + pd.Timedelta(days=1)
    while nxt.day_of_week >= 5:
        nxt = nxt + pd.Timedelta(days=1)
    return nxt


def _next_session(t: pd.Timestamp, ctx: Context) -> pd.Timestamp:
    if ctx.is_week_end:
        return t + pd.Timedelta(days=7 - t.day_of_week)  # following Monday
    nxt = _next_weekday(t)
    if ctx.sessions_left_in_month == 0 and nxt.month == t.month:
        first_next_month = (t + pd.offsets.MonthBegin(1)).normalize()
        nxt = first_next_month
        while nxt.day_of_week >= 5:
            nxt = nxt + pd.Timedelta(days=1)
    return nxt


class Strategy(BaseStrategy):
    universe = ["INDA"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        t = pd.Timestamp(ctx.date).normalize()
        weekday = _next_session(t, ctx).day_of_week
        if weekday == FRIDAY:
            return {TICKER: LONG_WEIGHT}
        if weekday == MONDAY:
            return {TICKER: SHORT_WEIGHT}
        return {TICKER: 0.0}
