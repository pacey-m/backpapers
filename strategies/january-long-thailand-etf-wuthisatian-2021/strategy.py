"""January-only long Thailand ETF.

Paper: Wuthisatian, R. (2021), "An examination of calendar anomalies: evidence
from the Thai stock market", Journal of Economic Studies.
doi:10.1108/jes-06-2020-0298

Rules (meta.json "rules"):
1. Use THD adjusted closing prices and decide on the last NYSE session of each
   month.
2. On the last session of December, set the THD weight to +1.0, so the position
   is entered at the next session's close.
3. On the last session of January, set the THD weight to 0 and hold cash.
4. At every other month-end (February to November), keep the weight at 0.
5. The strategy is in the market about 1 month in 12, so it is out about 92% of
   the time. Cash earns nothing.

Implementation notes
* The weight depends only on the calendar. At a month-end decision it is 1.0
  when the decision date is in December and 0.0 otherwise. This holds THD from
  the first session of January to the first session of February, because orders
  fill at the next session's close.
* The engine makes one forced first decision two sessions before 2018-01-01.
  That date falls in December but is not the last session of December, so the
  rules do not call for an entry there. It returns 0.0, and the real entry
  comes at the December month-end decision two sessions later.
* Prices are not used, so a minimal lookback is enough.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "THD"
ENTRY_MONTH = 12  # decide to enter on the last session of December
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.is_month_end and ctx.date.month == ENTRY_MONTH:
            return {TICKER: LONG_WEIGHT}
        return {TICKER: 0.0}
