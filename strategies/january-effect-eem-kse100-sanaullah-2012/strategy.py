"""January seasonal effect on emerging markets (KSE 100 behavioral anomaly proxy).

Paper: Sanaullah, A. (2012), "How Behavioral Aspects Affect Market Efficiency -
Evidence from KSE 100 index", Global Journal of Management and Business
Research. https://journalofbusiness.org/index.php/index/article/view/729

Rules (meta.json "rules"):
1. At the last session of each month, decide the target weight for the
   following month.
2. If the month that is ending is December, set EEM weight to 1.0 (long for
   January).
3. In every other month-end decision, including the one at the end of January,
   set EEM weight to 0 and hold cash.
4. The strategy is therefore invested about 1/12 of the time and in cash the
   rest of the time. No leverage and no shorts.

Implementation notes
* The decision uses the calendar month of the decision date ``ctx.date``. A
  decision in December returns EEM = 1.0. The order fills at the next session's
  close, which is roughly the first session of January. The decision at the end
  of January, like every other non-December month-end, returns EEM = 0.0.
* The engine makes one forced first decision two sessions before 2018-01-01.
  That date falls in late December 2017 but is not a month-end. It is treated
  like any December decision, so the strategy is long for January 2018.
* Prices are not needed for the signal. lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EEM"
JANUARY_WEIGHT = 1.0
DECEMBER = 12


class Strategy(BaseStrategy):
    universe = ["EEM"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.date.month == DECEMBER:
            return {TICKER: JANUARY_WEIGHT}
        return {TICKER: 0.0}
