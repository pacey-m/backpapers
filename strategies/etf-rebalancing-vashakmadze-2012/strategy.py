"""Annually rebalanced 75/25 stock and short Treasury ETF portfolio.

Paper: Vashakmadze, T. (2012), "ETF Portfolio Rebalancing for Retail Investors",
Global Academic Society Journal: Social Science Insight 5(13), 13-22.

Rules (meta.json "rules"):
1. Trade two ETFs, long only and without leverage, with target weights of 75% SPY
   and 25% SHY. The portfolio is always fully invested and is never out of the
   market.
2. At the first decision date, when nothing is held yet, buy the target mix: 75%
   SPY and 25% SHY.
3. At the last NYSE session of each December (our choice of date for the annual
   schedule), reset the weights to 75% SPY and 25% SHY.
4. At every other month-end, make no change: do not trade, and let the two
   weights drift with prices.

Implementation notes
* "Nothing is held yet" is read from ctx.holdings.
* On all other decision dates weights() returns None, so nothing is traded.
* The engine's forced first decision falls in late December 2017, before the last
  session of that month. The target mix is bought there (rule 2) and reset again
  at the December month-end (rule 3).
* The rules use no price history, so lookback is a single row.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TARGET = {"SPY": 0.75, "SHY": 0.25}
REBALANCE_MONTH = 12


class Strategy(BaseStrategy):
    universe = ["SPY", "SHY"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        annual_date = ctx.date.month == REBALANCE_MONTH and ctx.is_month_end
        if not ctx.holdings or annual_date:
            return dict(TARGET)
        return None
