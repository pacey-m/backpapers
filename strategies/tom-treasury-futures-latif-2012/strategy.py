"""Turn-of-the-month effect in Treasury futures.

Paper: Latif, M., Arshad, S., Fatima, M. and Farooq, S. (2012), "Market
Efficiency, Market Anomalies, Causes, Evidences, and Some Behavioral Aspects of
Market Anomalies", Research Journal of Finance and Accounting.

Rules (meta.json "rules"):
1. Universe: ZN=F and ZB=F. Decisions are made daily on NYSE sessions.
2. Define the turn-of-month window as the last NYSE session of a calendar month
   plus the first 2 NYSE sessions of the following month (3 sessions in total).
3. On a decision date that is the last session of a month, or the 1st session
   of the next month, target weight is +0.5 in ZN=F and +0.5 in ZB=F (gross
   exposure 1.0).
4. On the decision date that is the 2nd session of the new month, set both
   target weights to 0. The exit executes at the next session's close, so the
   position is held roughly from the last session of the month through the 3rd
   session of the next month.
5. On all other decision dates the target weights are 0 (flat). The strategy is
   in the market roughly 15-20% of the time.
6. No shorting and no leverage. Uninvested capital stays in cash earning nothing.

Implementation notes
* The calendar position comes from the engine's NYSE calendar flags:
  ``ctx.is_month_end`` (last session of the month) and
  ``ctx.session_of_month`` (1 = first session). These come from the published
  NYSE schedule, so no session is ever "missing" from the history.
* Rule 3 is read literally: the 0.5/0.5 target is sent on both the month-end
  and the 1st-session decision, so the 1st-session decision may trade a small
  amount to undo the drift since entry.
* Outside the window the target is 0 in both futures (an empty dict). When
  already flat this trades nothing.
* Only calendar flags are used; prices are not needed, so lookback is minimal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["ZN=F", "ZB=F"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        in_window = ctx.is_month_end or ctx.session_of_month == 1
        if in_window:
            return {"ZN=F": WEIGHT, "ZB=F": WEIGHT}
        return {"ZN=F": 0.0, "ZB=F": 0.0}
