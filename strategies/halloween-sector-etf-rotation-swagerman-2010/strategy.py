"""Halloween sector ETF rotation (Nov-Apr in, May-Oct cash).

Paper: Swagerman, D. M. and Novakovic, I. (2010), "Multi-National Evidence On
Calendar Patterns In Stock Returns: An Empirical Case Study On Investment
Strategy And The Halloween Effect", The International Journal of Business and
Finance Research 4(4), 23-42.

Rules (meta.json "rules"):
1. Decide on the last session of each month (monthly rebalance).
2. If the decision month is October, November, December, January, February or
   March, set weight 1/9 on each of XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV and
   XLY. The position is entered at the end of October and kept through the
   end-of-March decision.
3. If the decision month is April, May, June, July, August or September, set
   all weights to 0 (cash). The end-of-April decision exits the position, so
   the position is held from the end of October through the end of April.
4. Cash earns nothing. The strategy is out of the market about half the time.
5. Gross exposure is at most 100% of NAV, with no leverage and no shorts.

Implementation notes
* The decision month is the calendar month of ctx.date. The engine's one forced
  initial decision (two sessions before OOS_START, not a month-end) uses the
  same month test.
* While invested, each monthly decision resets the weights to 1/9 each.
* Prices are not used by the rule; lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
INVESTED_MONTHS = {10, 11, 12, 1, 2, 3}
WEIGHT = 1.0 / len(TICKERS)


class Strategy(BaseStrategy):
    universe = TICKERS
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        w = WEIGHT if ctx.date.month in INVESTED_MONTHS else 0.0
        return {t: float(w) for t in self.universe}
