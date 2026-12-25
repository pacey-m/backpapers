"""April-May small-cap India seasonal spread (SMIN minus INDA).

Paper: Harshita, H., Singh, S. and Yadav, S. S. (2019), "Unique Calendar
Effects in the Indian Stock Market: Evidence and Explanations", Journal of
Emerging Market Finance. doi:10.1177/0972652719831549

Rules (meta.json "rules"):
1. Universe: SMIN (long leg) and INDA (short leg). Rebalance monthly on the
   last session of each month.
2. At the last session of March and the last session of April, set target
   weights SMIN = +0.5 and INDA = -0.5 (gross exposure 1.0, roughly market
   neutral). The position is therefore held through April and through May.
3. At the last session of any other month (including the end of May), set
   both weights to 0 (flat).
4. Because trades execute at the next session's close, the position
   effectively covers April and May.
5. The strategy is in the market 2 months out of 12, so it is flat about 83%
   of the time. Idle capital earns nothing.

Implementation notes
* The signal depends only on the calendar month of the decision date
  (ctx.date). Prices are not used; lookback is kept minimal.
* The engine's one forced initial decision (late December 2017) is not a
  month-end; it falls in December, so it is flat, as rule 3 implies.
* Re-sending the March-end target at April-end rebalances the pair back to
  +0.5/-0.5 after a month of drift (rule 2 sets target weights at both dates).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_LEG = "SMIN"
SHORT_LEG = "INDA"
LEG_WEIGHT = 0.5
ENTRY_MONTHS = (3, 4)  # month-ends of March and April


class Strategy(BaseStrategy):
    universe = ["SMIN", "INDA"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.date.month in ENTRY_MONTHS:
            return {LONG_LEG: LEG_WEIGHT, SHORT_LEG: -LEG_WEIGHT}
        return {LONG_LEG: 0.0, SHORT_LEG: 0.0}
