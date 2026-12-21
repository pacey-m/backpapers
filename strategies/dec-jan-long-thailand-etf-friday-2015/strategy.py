"""December-January seasonal long in Thai equities.

Paper: Friday, H. S. and Bo, N. (2015), "Seasonality in the Thai Stock Index",
Global Economy and Finance Journal. doi:10.21102/gefj.2015.03.81.08

Rules (meta.json "rules"):
1. Universe: THD only. Decisions are made at the last NYSE session of each month.
2. If the month just ending is November or December, set the THD weight to +1.0,
   so the position is held from the end of November through the end of January.
   Trades execute at the next session's close.
3. In every other month-end, including January, set the weight to 0 and hold cash.
4. The strategy is long-only and never uses leverage or shorts. It is in the
   market about 2 months of 12, which is about 17% of the time, and out about 83%.

Implementation notes
* "The month just ending" is the calendar month of the decision date ctx.date.
* The engine's one forced initial decision, two sessions before OOS_START, is
  not a month-end. It falls in late December, so the same calendar-month test
  applies and the strategy goes long, as it would have at the end of November.
* Prices are not used by the signal; lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "THD"
LONG_MONTHS = (11, 12)
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["THD"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weight = LONG_WEIGHT if ctx.date.month in LONG_MONTHS else 0.0
        return {TICKER: float(weight)}
