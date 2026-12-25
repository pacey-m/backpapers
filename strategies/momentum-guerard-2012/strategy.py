"""US stock price momentum, winners minus losers.

Paper: Guerard, J. B., Xu, G. and Gultekin, M. N. (2012), "Investing with
Momentum: The Past, Present, and Future", The Journal of Investing 21(1).
doi:10.3905/joi.2012.21.1.068

Rules (meta.json "rules"):
1. Decide on the last session of each month. The candidates are the S&P 500
   members on that date.
2. For each candidate, take month-end adjusted closes (the last available close
   in each calendar month), with month t the month that ends on the decision
   date.
3. The momentum score is the close at month-end t-1 divided by the close at
   month-end t-12, minus 1. This covers 11 months of returns and skips the most
   recent month.
4. A candidate is eligible only if it has a price at month-end t-12, at
   month-end t-1 and on the decision date.
5. Rank the eligible stocks by score. With N eligible stocks, set
   n = floor(N / 10).
6. Hold the n highest-scoring stocks long, each with weight +1/n (+100% of NAV
   in total).
7. Hold the n lowest-scoring stocks short, each with weight -1/n (-100% of NAV
   in total).
8. All other stocks have zero weight. Gross exposure is 200% and net exposure
   is zero. Positions are reset to these weights at every month-end.

Implementation notes
* The columns of ``prices`` are the index members on the decision date.
* Month-end closes are the last non-missing close of each calendar month. Months
  are looked up by calendar period, and nothing is forward-filled across a month
  with no price.
* Month t is the calendar month of the decision date. The engine's one forced
  initial decision is not a month-end; it uses the same month definitions.
* Ties in score are ordered by ticker name.
* If there are fewer than 13 month-ends of history, or n is 0, all weights are
  zero.
* Weights are scaled by 0.999999 so that rounding cannot push gross exposure
  above 2.
* lookback = 280 sessions always reaches back to the last close of month t-12.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 12
SKIP_MONTHS = 1
BUCKETS = 10
SCALE = 0.999999


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        current = ctx.date.to_period("M")
        start = current - FORMATION_MONTHS
        end = current - SKIP_MONTHS
        if len(month_end) <= FORMATION_MONTHS or start not in month_end.index or end not in month_end.index:
            return {}

        first = month_end.loc[start]
        last = month_end.loc[end]
        eligible = first.notna() & last.notna() & prices.iloc[-1].notna()

        score = last[eligible] / first[eligible] - 1.0
        score = score[np.isfinite(score)]
        n = len(score) // BUCKETS
        if n == 0:
            return {}

        ranked = score.sort_index().sort_values(ascending=False, kind="stable")
        size = SCALE / n
        target = {ticker: size for ticker in ranked.index[:n]}
        target.update({ticker: -size for ticker in ranked.index[-n:]})
        return target
