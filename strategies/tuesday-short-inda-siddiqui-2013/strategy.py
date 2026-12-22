"""Tuesday short on the India ETF (INDA).

Paper: Siddiqui, T. A. and Narula, I. (2013), "Market Efficiency and Anomalies:
Evidences from S&P CNX NIFTY", Vision: The Journal of Business Perspective.
doi:10.1177/0972262913496728

Rules (meta.json "rules"):
1. Trade only INDA, with target weights of -1.0 or 0.0 and daily decisions.
2. A decision on date d fills at the close of the next session, so the weights
   are set one session ahead to make the short span Monday close to Tuesday close.
3. On each Friday session (the last session before a Monday), set the target
   weight to -1.0. It fills at Monday's close.
4. On each Monday session, set the target weight to 0.0. It fills at Tuesday's
   close, so the short earns the Monday-to-Tuesday return.
5. On all other sessions the target weight is 0.0 (cash, earning nothing).
6. The strategy is therefore short about one day in five and in cash otherwise.

Implementation notes
* "Friday session (the last session before a Monday)" is read as the last
  session of the week, ``ctx.is_week_end``. When Friday is a holiday, the
  Thursday session plays its role, as the extraction notes say.
* If Monday is a US holiday, the week-end decision fills at Tuesday's close and
  the Tuesday decision (0.0) fills at Wednesday's close, so the short covers
  Tuesday to Wednesday (the approximate holiday handling noted in meta.json).
* Every other session returns 0.0; when already flat this trades nothing and
  costs nothing.
* The signal uses only the calendar, so no price history is needed; lookback is
  kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "INDA"
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["INDA"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.is_week_end:
            return {TICKER: SHORT_WEIGHT}
        return {TICKER: 0.0}
