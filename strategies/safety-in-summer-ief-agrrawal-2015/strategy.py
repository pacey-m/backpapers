"""Safety in Summer: intermediate Treasuries from May to August.

Paper: Agrrawal, P. and Skaves, M. (2015), "Seasonality in Stock and Bond ETFs
(2001-2014): The Months Are Getting Mixed Up but Santa Delivers on Time",
The Journal of Investing 24(3), 129-. doi:10.3905/joi.2015.24.3.129

Rules (meta.json "rules"):
1. Trade only IEF, with a monthly rebalance on the last NYSE session of each month.
2. On the last session of April, May, June and July, set the IEF target weight
   to 1.0 (fully long, no leverage).
3. On the last session of every other month (August through March), set the IEF
   weight to 0 and hold cash.
4. This gives a holding period from the end of April to the end of August. The
   position is out of the market about 8 months of every 12.
5. Cash earns nothing. No shorting or leverage. Trades fill at the next
   session's close.

Implementation notes
* The weight depends only on the calendar month of the decision date
  (ctx.date.month): 1.0 in April-July, 0.0 otherwise. Prices are not used.
* The engine's one forced initial decision (late December, not a month-end) is
  handled by the same month rule, so it gives weight 0 (December is out).
* lookback is kept small because no price history is needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "IEF"
LONG_MONTHS = frozenset({4, 5, 6, 7})
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["IEF"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weight = LONG_WEIGHT if int(ctx.date.month) in LONG_MONTHS else 0.0
        return {TICKER: float(weight)}
