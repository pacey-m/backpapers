"""Sell in May on US ESG equities.

Paper: Pavlova, I., Whitworth, J. and De Boyrie, M. E. (2022), "The Sell-in-May
effect in ESG indices", Managerial Finance. doi:10.1108/mf-12-2021-0590

Rules (meta.json "rules"):
1. The strategy decides once a month, on the last session of each month, which
   position to hold during the following month.
2. On the last session of October, November, December, January, February and
   March (so the following month is November to April), set the target weights
   to 50% DSI and 50% NUSC.
3. On the last session of April, May, June, July, August and September (so the
   following month is May to October), set both weights to zero and hold cash,
   which earns nothing.
4. Trades execute at the close of the session after the decision. No price-based
   signal or lookback is used.
5. The strategy is out of the market about half of the time (six months of each
   year).

Implementation notes
* Only the calendar month of the decision date (ctx.date) is used.
* The engine's forced initial decision is not a month-end; the same month rule
  is applied to it, so a late-December start is invested straight away.
* The target weights are re-sent at every month-end, so the two funds are reset
  to equal weight each month while invested.
* lookback = 1 because no price history is needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

INVESTED_DECISION_MONTHS = (10, 11, 12, 1, 2, 3)
SLICE = 0.50


class Strategy(BaseStrategy):
    universe = ["DSI", "NUSC"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weight = SLICE if ctx.date.month in INVESTED_DECISION_MONTHS else 0.0
        return {ticker: weight for ticker in self.universe}
