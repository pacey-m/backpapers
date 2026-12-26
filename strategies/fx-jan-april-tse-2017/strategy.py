"""January and April seasonality in currency futures.

Paper: Tse, Y. (2017), "Return seasonality in the foreign exchange market",
Applied Economics Letters. doi:10.1080/13504851.2017.1290766

Rules (meta.json "rules"):
1. The universe is seven currency futures: 6E=F, 6J=F, 6B=F, 6A=F, 6C=F, 6S=F
   and 6N=F. A long position in any of them is long the foreign currency against
   the US dollar.
2. Decide on the last session of each month. The target weights depend only on
   the calendar month that is about to begin.
3. At the last session of December (the coming month is January), set each
   future's weight to -1/7, a total short notional of 100% of NAV.
4. At the last session of March (the coming month is April), set each future's
   weight to +1/7, a total long notional of 100% of NAV.
5. At every other month-end, set all weights to 0. This closes the January
   position at the end of January and the April position at the end of April.
6. If a future has no price on the decision date, give it weight 0 and split the
   100% notional equally among the futures that do have a price.
7. Orders fill at the next session's close, so each position runs from the close
   of the first session of its month to the close of the first session of the
   following month. The strategy is out of the market about 10 months of every
   year.

Implementation notes
* The coming month is (decision date month % 12) + 1.
* The engine's one forced initial decision, two sessions before OOS_START, is
  not a month-end. It falls in December, so under the calendar-month reading of
  rule 2 it opens the January short (slightly earlier than rule 7 describes).
* Only the decision date's price is used (to check which futures are priced),
  so lookback = 1.
* Every decision returns explicit weights, including zeros, never "no change".
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

# Coming calendar month -> direction of the basket (other months are flat).
SIDE_BY_MONTH = {1: -1.0, 4: 1.0}
TOTAL_NOTIONAL = 1.0


class Strategy(BaseStrategy):
    universe = ["6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F", "6N=F"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}
        coming_month = ctx.date.month % 12 + 1
        side = SIDE_BY_MONTH.get(coming_month, 0.0)
        if side == 0.0:
            return target

        last = prices.iloc[-1]
        priced = [t for t in self.universe if t in last.index and pd.notna(last[t])]
        for ticker in priced:
            target[ticker] = side * TOTAL_NOTIONAL / len(priced)
        return target
