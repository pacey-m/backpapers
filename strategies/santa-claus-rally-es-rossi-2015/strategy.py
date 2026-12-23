"""Year-end Santa Claus rally in S&P 500 futures.

Paper: Rossi, M. (2015), "The efficient market hypothesis and calendar
anomalies: a literature review", International Journal of Managerial and
Financial Accounting. doi:10.1504/ijmfa.2015.074905

Rules (meta.json "rules"):
1. Use ES=F daily closes and the NYSE session calendar on each rebalance date.
2. Define the window as the last 5 NYSE sessions of December plus the first 2
   sessions of January.
3. To capture returns on those 7 sessions given next-close execution, the
   target weight on a decision date is +1.0 if that date is the 6th-from-last
   session of December, any later December session, or the 1st session of
   January.
4. Otherwise the target weight is 0, including after the close of the 2nd
   January session, which triggers the exit.
5. Never short. Cash earns nothing.
6. The strategy is expected to be flat about 97% of the time.

Implementation notes
* The December window is located with ``ctx.sessions_left_in_month``, which
  comes from the published NYSE calendar and is therefore not look-ahead. The
  6th-from-last December session has 5 sessions left in the month, so the
  long condition in December is ``sessions_left_in_month <= 5``. The 1st
  session of January has ``session_of_month == 1``. This avoids guessing the
  end of December from price rows that do not yet exist.
* Entry/exit handling: inside the window the strategy enters at +1.0 if flat
  and otherwise returns None (keep the position, no daily re-sizing). Outside
  the window it closes any position (weight 0.0) and otherwise returns None.
  Holding +1.0 through the window, as the rules' target, means the position
  drifts with price instead of being reset each day.
* The weight is the notional exposure: +1.0 is long S&P 500 futures worth 100%
  of NAV.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "ES=F"
LONG_WEIGHT = 1.0
DEC_SESSIONS_LEFT_MAX = 5   # 6th-from-last December session has 5 sessions after it
JAN_LAST_LONG_SESSION = 1   # long target on the 1st January session only


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        month = ctx.date.month
        in_window = (
            (month == 12 and ctx.sessions_left_in_month <= DEC_SESSIONS_LEFT_MAX)
            or (month == 1 and ctx.session_of_month <= JAN_LAST_LONG_SESSION)
        )
        held = ctx.holdings.get(TICKER, 0.0) != 0.0
        if in_window:
            return None if held else {TICKER: LONG_WEIGHT}
        return {TICKER: 0.0} if held else None
