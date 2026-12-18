"""January effect: long IWM / short SPY in January only.

Paper: Luu, C. T., Pham, C. H. and Pham, L. (2016), "Seasonality Effect on the
Vietnamese Stock Exchange", International Journal of Financial Research 7(3),
28-40. doi:10.5430/ijfr.v7n3p28

Rules (meta.json "rules"):
1. Decide at each month-end session (monthly rebalance).
2. At the last session of December, set target weights IWM = +0.5 and
   SPY = -0.5 (gross exposure 1.0, net zero).
3. Keep these weights through the month of January; at each other month-end
   during January there is none, since January has only one month-end.
4. At the last session of January, set both weights to 0.
5. At all other month-ends (February to November), hold weights of 0 in both
   ETFs; cash earns nothing.
6. The strategy is invested about 1 month in 12 and flat about 11 months in 12.
7. Trades execute at the next session's close under the engine's standard rule,
   so the position runs from the first January session's close to the first
   February session's close.

Implementation notes
* Only the calendar month of the decision date matters: a December decision
  sets the spread, any other month's decision sets both weights to 0.
* The engine's one forced initial decision (two sessions before OOS_START,
  i.e. in late December 2017) is not a month-end, but it falls in December, so
  it enters the spread; it is treated as standing in for the December month-end.
* lookback is minimal because no price signal is used.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

ENTRY_MONTH = 12
LONG_WEIGHT = 0.5
SHORT_WEIGHT = -0.5


class Strategy(BaseStrategy):
    universe = ["IWM", "SPY"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.date.month == ENTRY_MONTH:
            return {"IWM": LONG_WEIGHT, "SPY": SHORT_WEIGHT}
        return {"IWM": 0.0, "SPY": 0.0}
