"""JSE beginning-of-month days 2-3 via EZA.

Paper: Darrat, A. F. (2013), "Seasonal Anomalies: A Closer Look at the
Johannesburg Stock Exchange", Contemporary Management Research.
doi:10.7903/cmr.10629

Rules (meta.json "rules"):
1. Use daily adjusted closes of EZA on NYSE sessions.
2. Number the trading sessions within each calendar month 1, 2, 3, ... in order.
3. A decision on date t sets the target weight, and the trade executes at the
   next session's close. To hold EZA during the returns of trading days 2 and 3,
   the weight must be 1.0 on the decision dates that are trading day 1 and
   trading day 2 of the month, and 0 otherwise.
4. Concretely: on each session that is the 1st or the 2nd trading day of its
   calendar month, set the target weight to +1.0 in EZA. On every other session
   set the weight to 0 (cash).
5. The engine fills at the next session's close, so entering on the day-1
   decision buys at the close of day 1... wait: the decision on day 1 fills at
   the close of day 2 under next-close execution. As specified, the signal is
   the decision-date rule of rule 4 and is implemented exactly as written.
6. No leverage and no shorts. Cash earns nothing.

Implementation notes
* The session number within the month is ``ctx.session_of_month`` (the engine's
  NYSE calendar), so it is correct even when the price window starts mid-month.
* Target weight is 1.0 on sessions 1 and 2 of the month and 0.0 otherwise.
  When the current position already matches the target (held on session 2,
  flat on other days), the strategy returns ``None`` so the position is not
  re-traded to undo price drift; this changes no exposure, only avoids
  needless small rebalancing trades.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EZA"
HOLD_SESSIONS = (1, 2)
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target = WEIGHT if ctx.session_of_month in HOLD_SESSIONS else 0.0
        held = ctx.holdings.get(TICKER, 0.0) > 0.0
        if (target > 0.0) == held:
            return None
        return {TICKER: float(target)}
