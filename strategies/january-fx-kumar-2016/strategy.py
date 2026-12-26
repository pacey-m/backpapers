"""January effect in major currencies against the dollar.

Paper: Kumar, S. and Pathak, R. (2016), "Do the calendar anomalies still exist?
Evidence from Indian currency market", Managerial Finance.
doi:10.1108/mf-05-2015-0146

Rules (meta.json "rules"):
1. Rebalance on the last session of each month; the resulting target is held
   until the next monthly rebalance.
2. At the last session of December, set the target to: EUR_USD +1/3 (long euro),
   GBP_USD +1/3 (long pound), USD_JPY -1/3 (short dollar against yen, which is
   long yen). Gross exposure is 100% of NAV.
3. At the last session of every other month, including January, set all three
   weights to 0 (flat).
4. Trades execute at the next session's close, so the position runs from the
   close of the first session of January to the close of the first session of
   February.
5. The strategy is out of the market about 11 months of every 12.

Implementation notes
* Only the month of the decision date is used; no price history is needed.
* The engine's one forced initial decision is not a month-end. The simplest
  reading is to apply the same month test to it: a December date gets the
  January target, any other month is flat.
* Flat months return explicit zero weights, not "no change".
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

ENTRY_MONTH = 12
SLICE = 1.0 / 3.0
JANUARY_TARGET = {"EUR_USD": SLICE, "GBP_USD": SLICE, "USD_JPY": -SLICE}


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "GBP_USD", "USD_JPY"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.date.month == ENTRY_MONTH:
            return dict(JANUARY_TARGET)
        return {pair: 0.0 for pair in self.universe}
