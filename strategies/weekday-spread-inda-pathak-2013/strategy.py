"""Indian equity day-of-week spread (Friday long, Monday short).

Paper: Pathak, M. R. (2013), "Stock Market Seasonality: A Study of the Indian
Stock Market (NSE)", PARIPEX - Indian Journal of Research.

Rules (meta.json "rules"):
1. Instrument: INDA only. The decision is made at each daily close and the
   order fills at the next session's close, so a position decided at the close
   of day t earns the return of session t+2 (close t+1 to close t+2).
2. Goal: hold +1.0 INDA over the return of each Friday session (Thursday close
   to Friday close), hold -1.0 INDA over the return of each Monday session
   (previous Friday close to Monday close), and hold 0 otherwise.
3. Therefore, at the close of Tuesday, set the target to +1.0 (it fills
   Wednesday close and earns Thursday's return; see notes_for_coder for the
   exact schedule).
4. Schedule by decision weekday, with each target replacing the previous one:
   Wednesday decision -> +1.0 (fills Thursday close, earns Friday's return);
   Thursday decision -> 0 (fills Friday close, flat over the weekend leg);
   Friday decision -> -1.0 (fills Monday close, earns Tuesday's return).

Implementation notes (conflict between the rules, resolved in favour of rule 2)
* Rules 3 and 4 contradict rule 2 and each other. Under rule 1's timing, a
  Friday decision fills at Monday's close and therefore earns Tuesday's return,
  not Monday's (rule 4 says so itself), and a Tuesday decision earns Thursday's
  return (rule 3). Implementing rule 4 would make this a "long Friday / short
  Tuesday" strategy, which contradicts rule 2, the name and the summary.
* This file implements the goal in rule 2 with the timing in rule 1. The
  schedule by decision weekday, each target replacing the previous one, is:
    Wednesday -> +1.0  (fills Thursday close, earns Friday's return)
    Thursday  -> -1.0  (fills Friday close, earns Monday's return)
    Friday    ->  0.0  (fills Monday close, flat afterwards)
    Monday    ->  0.0
    Tuesday   ->  0.0
* Holidays: the schedule uses the actual weekday of the decision session, as
  the extraction notes ask. When a holiday shifts sessions (for example a
  Thursday or Monday holiday), the earned session may not be exactly the
  Friday or Monday session. The future calendar is not used.
* The target is returned on every decision date. Re-sending the same 0.0
  target does not trade.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "INDA"
# Decision weekday (Monday = 0) -> target INDA weight.
SCHEDULE = {0: 0.0, 1: 0.0, 2: 1.0, 3: -1.0, 4: 0.0}


class Strategy(BaseStrategy):
    universe = ["INDA"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weekday = int(pd.Timestamp(ctx.date).day_of_week)
        return {TICKER: float(SCHEDULE.get(weekday, 0.0))}
