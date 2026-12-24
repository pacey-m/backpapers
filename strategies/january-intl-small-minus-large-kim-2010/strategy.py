"""International January small-minus-large spread (SCZ vs EFA).

Paper: Kim, D. (2010), "Information Uncertainty Risk and Seasonality in
International Stock Markets", Asia-Pacific Journal of Financial Studies.
doi:10.1111/j.2041-6156.2010.00011.x

Rules (meta.json "rules"):
1. Decisions are made monthly on the last session of each month. Trades fill
   at the next session's close.
2. At the last session of December, set weights to +0.5 SCZ and -0.5 EFA
   (gross exposure 1.0).
3. At the last session of January, set both weights to 0. Hold no position
   from the end of January until the end of the next December.
4. At every other month-end the target weights are 0 for both ETFs, so the
   strategy is flat about 11 months of the year.
5. Uninvested capital stays in cash earning nothing.

Implementation notes
* The month is read from the decision date (ctx.date). A December decision
  returns the spread; any other month returns zero weights.
* The engine's one forced initial decision falls two sessions before
  2018-01-01, so it is in late December but not the month-end. It is treated
  as standing in for the December month-end (the simplest reading), so the
  January 2018 spread is held. The real December month-end decision that
  follows returns the same targets.
* Prices are not needed for the signal; lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

ENTRY_MONTH = 12  # December month-end: open the January spread
LONG_WEIGHT = 0.5
SHORT_WEIGHT = -0.5


class Strategy(BaseStrategy):
    universe = ["SCZ", "EFA"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if int(ctx.date.month) == ENTRY_MONTH:
            return {"SCZ": LONG_WEIGHT, "EFA": SHORT_WEIGHT}
        return {"SCZ": 0.0, "EFA": 0.0}
