"""First-half-of-month seasonality in Indian equities (INDA).

Paper: Desai, J., Joshi, N. A., Chokshi, A. and Dave, A. R. (2011), "A Study of
Seasonality Based Trading Strategy for Indian Stocks and Indices", SSRN
Electronic Journal. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1829956

Rules (meta.json "rules"):
1. Work on INDA daily closes and decide each session.
2. Define the holding window as the last 2 sessions of each calendar month plus
   the first 10 sessions of the next month (roughly the first half of the
   month); the window is identified from the calendar month of each session in
   the price history.
3. On the decision date, if the NEXT session falls inside the window, the
   target weight is +1.0 in INDA; otherwise 0 (cash). Fills occur at the next
   close, so the position effectively covers the window sessions' returns after
   the first one.
4. Because the data show session dates, count the last 2 sessions of a month as
   those whose following session is in a different month (or the one before it).
5. No shorting and no leverage. The strategy is expected to be out of the
   market about 40% of the time.

Implementation notes
* The next session is not in ``prices`` (it lies after t), so its position in
  the month comes from the published NYSE calendar via ``ctx``, which is not
  look-ahead and gives the same month membership as the session dates:
  - if ``ctx.sessions_left_in_month == 0``, the next session is the first
    session of the next month (inside the window);
  - otherwise the next session is in t's month, at position
    ``ctx.session_of_month + 1`` from the start and with
    ``ctx.sessions_left_in_month - 1`` sessions after it. It is in the window
    if it is among the first 10 (position <= 10) or among the last 2 (fewer
    than 2 sessions after it, i.e. ``sessions_left_in_month <= 2``).
* When the current holding already matches the target (held and target 1.0,
  or flat and target 0), the strategy returns None so the position is not
  re-traded every day; a held 100% position simply drifts with its price.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "INDA"
FIRST_SESSIONS = 10   # first N sessions of the month in the window
LAST_SESSIONS = 2     # last N sessions of the month in the window
LONG_WEIGHT = 1.0


def next_session_in_window(ctx: Context) -> bool:
    """True if the session after ctx.date falls in the holding window."""
    if ctx.sessions_left_in_month == 0:
        return True  # next session is the first of the next month
    next_position = ctx.session_of_month + 1
    sessions_after_next = ctx.sessions_left_in_month - 1
    return next_position <= FIRST_SESSIONS or sessions_after_next < LAST_SESSIONS


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target_long = next_session_in_window(ctx)
        held = ctx.holdings.get(TICKER, 0.0) > 0.0
        if target_long == held:
            return None
        return {TICKER: LONG_WEIGHT if target_long else 0.0}
