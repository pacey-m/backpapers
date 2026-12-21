"""Halloween effect on US equity index futures (Nov-Apr long, May-Oct cash).

Paper: Haggard, K. S., Jones, J. S. and Witte, H. D. (2015), "Black cats or
black swans? Outliers, seasonality in return distribution properties, and the
Halloween effect", Managerial Finance. doi:10.1108/mf-07-2014-0190

Rules (meta.json "rules"):
1. Universe: ES=F, NQ=F, RTY=F, YM=F, equal weight.
2. Decision at the last session of each month, applying to the following
   calendar month.
3. If the current month is October, November, December, January, February or
   March (so the next month is November through April), set each future's
   weight to +0.25 (total gross exposure 1.0).
4. Otherwise (current month April through September, so the next month is May
   through October) set all weights to 0 and stay in cash.
5. No shorting and no leverage. The strategy is expected to be out of the
   market about half the time.

Implementation notes
* The signal depends only on the calendar month of the decision date
  (ctx.date); prices are not used, so the futures' back-adjusted levels play no
  role.
* The engine's one forced initial decision (two sessions before OOS_START, in
  late December) is not a month-end; the same rule is applied to its month
  (December -> long), which matches the position the rule calls for in January.
* Orders execute at the next session's close (engine EXEC_LAG), so each month's
  position is entered at the close of the first session of the new month.
* Weights are notional exposure; futures need no cash and pay no borrow rate.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_DECISION_MONTHS = {10, 11, 12, 1, 2, 3}
WEIGHT = 0.25


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "RTY=F", "YM=F"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        w = WEIGHT if int(ctx.date.month) in LONG_DECISION_MONTHS else 0.0
        return {t: float(w) for t in self.universe}
