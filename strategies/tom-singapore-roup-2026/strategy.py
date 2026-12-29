"""Singapore turn-of-the-month timing.

Paper: Roup, A. (2026), "The Turn of the Month Is at the End of the Month in
Jakarta: Calendar Premia in Southeast Asian Equity Markets, Their Anatomy and
Decay, 2000-2026", Zenodo. doi:10.5281/zenodo.24680410

Rules (meta.json "rules"):
1. Trade one instrument, EWS. Hold it at 100% of NAV during the
   turn-of-the-month window and hold 0% (cash, earning nothing) at all other
   times. The strategy is expected to be out of the market about 80% of the time.
2. The window days are the last NYSE session of each calendar month and the
   first three NYSE sessions of the following month. A day's return is the
   close-to-close return ending on that day.
3. The position must be bought at the close of the second-to-last session of the
   month and sold at the close of the third session of the new month. Because
   orders fill at the next session's close, on each daily decision date d set the
   target weight to 1.0 if the session two sessions after d is a window day, and
   to 0.0 otherwise.
4. Apply no trend filter, stop or volatility scaling: there is one purchase and
   one sale each month.

Implementation notes
* The session two after d is located with ctx.session_of_month and
  ctx.sessions_left_in_month, which come from the published NYSE schedule, not
  from the price data. Every month has far more than five sessions, so:
    - sessions_left_in_month == 2: d+2 is the last session of d's month;
    - sessions_left_in_month == 1 or 0: d+2 is the first or second session of
      the next month;
    - session_of_month == 1: d+2 is the third session of d's month;
    - otherwise d+2 is outside the window.
* The target (1.0 or 0.0) is returned on every decision date. The signal does not
  use prices, so lookback is 1.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EWS"
EXPOSURE = 1.0
FIRST_SESSIONS = 3   # window days at the start of a month
LEAD_SESSIONS = 2    # the weight set at d is for the return ending at d + 2


class Strategy(BaseStrategy):
    universe = ["EWS"]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        # d+2 is the month's last session, or falls in the first two of the next month.
        around_month_end = ctx.sessions_left_in_month <= LEAD_SESSIONS
        # d+2 is still within the first three sessions of d's own month.
        early_in_month = ctx.session_of_month + LEAD_SESSIONS <= FIRST_SESSIONS
        in_window = around_month_end or early_in_month
        return {TICKER: EXPOSURE if in_window else 0.0}
