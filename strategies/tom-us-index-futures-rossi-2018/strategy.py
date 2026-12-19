"""Turn-of-month on US equity index futures (last session to third session).

Paper: Rossi, M. and Gunardi, A. (2018), "Efficient Market Hypothesis And Stock
Market Anomalies: Empirical Evidence In Four European Countries", Journal of
Applied Business Research 34(1). doi:10.19030/jabr.v34i1.10111

Rules (meta.json "rules"):
1. Universe: ES=F, NQ=F, RTY=F, YM=F (front contracts). Rebalance daily on
   NYSE sessions.
2. Holding window: the position is held from the close of the last session of
   each calendar month to the close of the third session of the following
   month. That is the last-session return plus the returns of sessions 1, 2
   and 3 of the next month, 4 daily returns in total.
3. Because trades execute at the next session's close, set the target weights
   as follows. On a decision date that is the second-to-last session of the
   month, or the first session of the next month, target +0.25 in each of the
   four futures. The sum of absolute weights is then 1.0.
4. On the decision date that is the second session of the month, set all
   weights to 0. This fills at the third session's close and ends the position.
5. On every other day the target is 0 in all four futures. Never short.
6. The position is flat outside the window, about 80% of the time. No signal,
   filter or leverage is used.

Implementation notes
* Month membership comes from ctx (NYSE sessions): ``sessions_left_in_month``
  and ``session_of_month``.
* Ambiguity 1: rule 3 lists only the second-to-last session and session 1 as
  long decisions, but rule 5 read literally would target 0 on the last session,
  which (filling at session 1's close) would break the window of rule 2 for one
  session. Following rule 2 and the extraction notes ("the position stays long
  through decisions on the last session and on session 1"), the last session
  of the month also targets +0.25.
* Ambiguity 2: rule 2 says "4 daily returns" including the last session's own
  return, but the explicit schedule in rule 3 enters at the last session's
  close, which earns the returns of sessions 1, 2 and 3. The explicit schedule
  of rules 3-4 is implemented as written.
* Target weights are returned explicitly every day (as the notes ask), so the
  25% weights are reset daily while in the window.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WEIGHT = 0.25


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "RTY=F", "YM=F"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        long_window = (
            ctx.sessions_left_in_month == 1      # second-to-last session: enter at last close
            or ctx.sessions_left_in_month == 0   # last session: keep through session 1
            or ctx.session_of_month == 1         # session 1: keep through session 2
        )
        if ctx.session_of_month == 2:            # session 2: exit at session 3's close
            long_window = False
        w = WEIGHT if long_window else 0.0
        return {t: float(w) for t in self.universe}
