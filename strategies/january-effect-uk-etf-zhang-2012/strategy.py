"""UK January effect: long EWU in January only.

Paper: Zhang, C. Y. and Jacobsen, B. (2012), "Are Monthly Seasonals Real? A
Three Century Perspective", Review of Finance (European Finance Review).
doi:10.1093/rof/rfs035

Rules (meta.json "rules"):
1. Decide on the last NYSE session of each month. Targets execute at the next
   session's close.
2. At the last session of December, set the EWU weight to 1.0, so the position
   is held through January.
3. At the last session of January, set the EWU weight to 0.
4. At every other month-end, keep the weight at 0 (cash, earning nothing).
5. The strategy is therefore invested about one month in twelve, and out of the
   market about 92% of the time.

Implementation notes
* Rules 2-4 together mean: the weight is 1.0 exactly when the decision date is
  the last session of December, and 0 at every other decision.
* The engine's one forced initial decision (two sessions before OOS_START) is
  not a month-end even though it falls in December. Rule 1 allows decisions only
  at month-ends, so that decision starts flat (weight 0), as the extraction notes
  say. The first January position is therefore taken at the end of December 2018.
* Returning 0 at month-ends when already flat trades nothing, so it costs nothing.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EWU"
LONG_WEIGHT = 1.0
ENTRY_MONTH = 12  # enter at the last session of December, hold through January


class Strategy(BaseStrategy):
    universe = ["EWU"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.is_month_end and ctx.date.month == ENTRY_MONTH:
            return {TICKER: LONG_WEIGHT}
        return {TICKER: 0.0}
