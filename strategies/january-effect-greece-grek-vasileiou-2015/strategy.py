"""January effect on Greek equities (GREK).

Paper: Vasileiou, E. and Samitas, A. (2015), "Does the financial crisis
influence the month and the trading month effects? Evidence from the Athens
Stock Exchange", Studies in Economics and Finance. doi:10.1108/sef-01-2014-0002

Rules (meta.json "rules"):
1. Decide at the last trading session of each month (monthly rebalance).
2. If the month just ending is December, set GREK weight to +1.0, which buys
   at the next session's close.
3. At every other month-end, including the end of January, set the weight to 0
   and stay in cash.
4. The strategy is therefore long GREK from the end of December to the end of
   January only.
5. No leverage and no shorting. Cash earns nothing.

Implementation notes
* With rebalance "M" the engine calls ``weights`` on the last NYSE session of
  each month, so the month of ``ctx.date`` is the month just ending.
* The engine's one forced initial decision, two sessions before 2018-01-01, is
  not a month-end. It falls in December, so the December rule applies there,
  which holds GREK through January 2018 as the rules intend. The cost is a long
  position a few sessions earlier than the regular December month-end.
* Prices are not needed for the signal; lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "GREK"
LONG_MONTH_END = 12  # December month-end: buy for January
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.date.month == LONG_MONTH_END:
            return {TICKER: WEIGHT}
        return {TICKER: 0.0}
