"""Sell in May on cyclical commodity futures.

Paper: Pavlova, I., Whitworth, J. and De Boyrie, M. E. (2022), "The Sell-in-May
effect in ESG indices", Managerial Finance. doi:10.1108/mf-12-2021-0590
The paper studies ESG equity indices. Applying its calendar rule to commodity
futures is an extension (see meta.json "replication").

Rules (meta.json "rules"):
1. The universe is six front-month futures: CL=F, BZ=F, HG=F, PL=F, PA=F and SI=F.
2. Decide once a month, on the last session of each month. Find the calendar month
   that follows the decision date.
3. If the following month is November, December, January, February, March or April,
   set each of the six futures to a long weight of 1/6 of NAV (total notional
   exposure 100%).
4. If the following month is May, June, July, August, September or October, set all
   six weights to zero (fully flat, no short position).
5. Weights are reset to equal at every month-end during the November-April season.
   No price signal, volatility scaling or stop-loss is used.
6. Trades execute at the next session's close, so the basket is bought at the close
   of the first session of November and sold at the close of the first session of
   May. The strategy is out of the market about half of the time.

Implementation notes
* The signal depends only on the decision date's month, so no price history is
  needed. The engine's forced initial decision follows the same rule.
* Flat months return explicit zero weights, not "no change".
* The rules do not cover a market with no price on the decision date. It gets zero
  weight and the others stay at 1/6 (its share is not redistributed).
* The next-session execution in rule 6 is handled by the engine.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

INVESTED_MONTHS = (11, 12, 1, 2, 3, 4)
SLICE = 1.0 / 6.0


class Strategy(BaseStrategy):
    universe = ["CL=F", "BZ=F", "HG=F", "PL=F", "PA=F", "SI=F"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        next_month = ctx.date.month % 12 + 1
        if next_month not in INVESTED_MONTHS:
            return {t: 0.0 for t in self.universe}
        close = prices.iloc[-1]
        return {t: (SLICE if pd.notna(close[t]) else 0.0) for t in self.universe}
