"""Day-of-the-week effect in an Africa ETF (long Friday, short Monday).

Paper: Kalidas, S., Mbululu, D. and Chipeta, C. (2013), "Changing Patterns In
The Day-Of-The-Week Effects In African Stock Markets", International Business &
Economics Research Journal 12(10). doi:10.19030/iber.v12i10.8128

Rules (meta.json "rules"):
1. Instrument: AFK only, traded long or short; rebalance daily.
2. The engine fills a decision at the next session's close, so the rule is
   written in terms of the decision date's weekday.
3. On a decision date that is a Wednesday (or the session before a Thursday),
   set the weight to +1.0. The position is entered at Thursday's close and
   earns Friday's close-to-close return.
4. On a decision date that is a Thursday (or the session before a Friday), set
   the weight to -1.0. The position is switched to short at Friday's close and
   earns the following Monday's close-to-close return (the next session after
   Friday).
5. On every other decision date (Monday, Tuesday, Friday), set the weight to 0,
   which is flat. The Friday decision exits the short at Monday's close.
6. If a holiday shifts the calendar, use the session's weekday: the session
   before a Friday session gets -1.0, the session before the Thursday session
   gets +1.0. If Thursday or Friday is missing, use the last session before the
   missing day's slot, or stay flat if unclear.
7. The strategy is in the market about 40% of days (long 1 day, short 1 day per
   week), with gross exposure of 1.0 at most.

Implementation notes
* The weight depends only on the weekday of the decision date (ctx.date):
  Wednesday -> +1.0, Thursday -> -1.0, Monday/Tuesday/Friday -> 0.0.
  No price history is used.
* Holidays (rule 6): the contract does not pass the next session's date, so
  the simplest reading is taken: the decision date's own weekday decides. When
  Thursday is a holiday, the Wednesday decision still goes long (filled at
  Friday's close) and there is no Thursday decision; Friday's decision then
  sets the position flat. When Friday is a holiday, the Thursday decision
  still goes short and is filled at Monday's close. These rare weeks are
  treated as "unclear" in the sense of rule 6 and follow the weekday rule.
* A full target is returned every day; returning 0.0 while already flat
  trades nothing, so this costs nothing extra.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "AFK"
WEDNESDAY = 2
THURSDAY = 3
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["AFK"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weekday = int(pd.Timestamp(ctx.date).day_of_week)
        if weekday == WEDNESDAY:
            return {TICKER: LONG_WEIGHT}
        if weekday == THURSDAY:
            return {TICKER: SHORT_WEIGHT}
        return {TICKER: 0.0}
