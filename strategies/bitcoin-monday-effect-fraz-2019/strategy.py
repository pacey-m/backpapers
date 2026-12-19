"""Bitcoin Monday seasonality.

Paper: Fraz, A., Hassan, A. and Chughtai, S. (2019), "Seasonality in Bitcoin
Market", NICE Research Journal. doi:10.51239/nrjss.v0i0.78

Rules (meta.json "rules"):
1. Use BTC-USD daily closes on the 24/7 UTC calendar. Rebalance daily.
2. The Monday return is the move from the Sunday 24:00 UTC close to the Monday
   24:00 UTC close.
3. Because trades fill at the next session's close, the decision on each
   Saturday sets the target weight to +1.0 (it fills at Sunday's close).
4. The decision on each Sunday sets the target weight to 0 (it fills at
   Monday's close).
5. On every other day the target weight is 0 (no change if already flat).
6. The strategy is long only. It is invested for one day a week (about 14% of
   the time) and holds cash otherwise, which earns nothing.

Implementation notes
* The weekday of a session is the weekday of its UTC date, read from
  ``ctx.date.day_of_week`` (Monday = 0, Saturday = 5, Sunday = 6).
* On a Saturday the target is +1.0. On any other day the target is 0: if
  BTC-USD is held it is closed with weight 0.0; if already flat the strategy
  returns ``None`` (no change), so nothing is traded.
* Prices are not needed for the signal; lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
ENTRY_WEEKDAY = 5  # Saturday decision -> fills at Sunday's close
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["BTC-USD"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if int(ctx.date.day_of_week) == ENTRY_WEEKDAY:
            return {TICKER: LONG_WEIGHT}
        if ctx.holdings.get(TICKER, 0.0) != 0.0:
            return {TICKER: 0.0}
        return None
