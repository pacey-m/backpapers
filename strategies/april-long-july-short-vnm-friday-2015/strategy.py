"""Vietnam April-long / July-short seasonal on VNM.

Paper: Friday, H. S. and Hoang, N. (2015), "Seasonality in the Vietnam Stock
Index", The International Journal of Business and Finance Research 9(1).

Rules (meta.json "rules"):
1. Decisions are taken on the last NYSE session of each month. Trades fill at
   the next session's close, so the position is held from roughly the first
   session of the target month to the first session of the next month.
2. At the last session of March, set VNM weight to +1.0, to be held through April.
3. At the last session of April, set the weight to 0.
4. At the last session of June, set VNM weight to -1.0, to be held through July.
5. At the last session of July, set the weight to 0.
6. At every other month-end, hold weight 0. The strategy is in the market about
   2 months of 12, and cash earns nothing.

Implementation notes
* The decision month alone sets the target: March month-end gives +1.0, June
  month-end gives -1.0, and every other month-end gives 0.
* The engine's one forced initial decision (two sessions before OOS_START, in
  December) is not a month-end. It returns 0, which matches the December rule.
  Any other non-month-end call also returns 0.
* Prices are not used. lookback is kept small because the rule needs no history.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "VNM"
LONG_DECISION_MONTH = 3   # last session of March -> long through April
SHORT_DECISION_MONTH = 6  # last session of June -> short through July
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if not ctx.is_month_end:
            return {TICKER: 0.0}
        month = ctx.date.month
        if month == LONG_DECISION_MONTH:
            return {TICKER: LONG_WEIGHT}
        if month == SHORT_DECISION_MONTH:
            return {TICKER: SHORT_WEIGHT}
        return {TICKER: 0.0}
