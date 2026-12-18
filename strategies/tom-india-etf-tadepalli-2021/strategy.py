"""Turn-of-the-month effect in Indian equities (INDA).

Paper: Tadepalli, M. S., Jain, R. K. and Metri, B. A. (2021), "An Enquiry into
the Persistence of Turn-of-the-Month Effect on Stock Markets in India: Insights
and Perspectives on a Seasonal Anomaly", Business Perspectives and Research.
doi:10.1177/2278533721994713

Rules (meta.json "rules"):
1. Universe: INDA only. Trading days are NYSE sessions.
2. Define the turn-of-month (TOM) window as the last trading day of each
   calendar month plus the first 3 trading days of the next month (4 sessions
   in total). Assumption: the abstract does not give the exact window, so the
   standard definition is used.
3. Target weight is +1.0 in INDA for positions that earn the close-to-close
   returns of the TOM window days. Because trades fill at the next session's
   close, the decision to enter is made at the close of the second-to-last
   trading day of the month (filled at the last day's close) and the position
   is held until the decision at the close of the 2nd trading day of the next
   month (filled at the 3rd day's close). Equivalently, the target weight is
   1.0 on decision dates from the second-to-last session of a month through
   the 2nd session of the next month, and 0 on all other dates.
4. Outside the window, hold cash (weight 0), which earns nothing. Never short
   and never use leverage.
5. Rebalance frequency is daily: weights are recomputed each session from the
   calendar position of that session within its month.
6. The strategy is expected to be out of the market about 70% of the time.

Implementation notes
* The calendar position comes from the engine's NYSE schedule:
  ``ctx.sessions_left_in_month`` 1 (second-to-last session) or 0 (last
  session), or ``ctx.session_of_month`` 1 or 2, gives target weight 1.0;
  every other session gives 0.0. With the one-session execution lag the
  position earns the close-to-close returns of the last session of the month
  and the first three sessions of the next month.
* Inside the window, a position that is already held is kept as it is
  (returned as ``None``) instead of being re-traded back to exactly 1.0 every
  day; the drift over at most three sessions is small, and this avoids paying
  costs for trades that only re-balance a single fully invested position.
* Only the calendar is used, so a short lookback suffices.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "INDA"
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None]:
        in_window = ctx.sessions_left_in_month <= 1 or ctx.session_of_month <= 2
        if not in_window:
            return {TICKER: 0.0}
        if ctx.holdings.get(TICKER, 0.0) > 0.0:
            return {TICKER: None}
        return {TICKER: WEIGHT}
