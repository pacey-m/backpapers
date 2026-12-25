"""Levy relative strength: price over its 27-week average, long-short.

Paper: Levy, R. A. (1967), "Relative Strength as a Criterion for Investment
Selection", The Journal of Finance 22(4), 595-610. doi:10.2307/2326004

Rules (meta.json "rules"):
1. Decide on the last session of each week. Take weekly closes as the adjusted
   close on the last session of each week, including the current one.
2. A stock is eligible if it is an S&P 500 member on the decision date and has a
   valid close for all of the last 27 weekly closes. Let N be the number of
   eligible stocks.
3. For each eligible stock compute the relative-strength ratio: the current
   weekly close divided by the simple average of the last 27 weekly closes (the
   current one and the 26 before it).
4. Rank eligible stocks by this ratio from highest (rank 1) to lowest (rank N),
   breaking ties by ticker in alphabetical order. Let n be 10% of N, rounded to
   the nearest whole number.
5. Long book: keep every stock already held long whose rank is no worse than
   0.80 x N. Sell any held long that ranks worse than that or is no longer
   eligible.
6. If the long book then holds fewer than n stocks, add the highest-ranked
   eligible stocks not already held until it holds n.
7. Short book (mirror image): keep every stock already held short whose rank is
   worse than 0.20 x N. Cover any held short that ranks 0.20 x N or better or is
   no longer eligible.
8. If the short book then holds fewer than n stocks, add the lowest-ranked
   eligible stocks not already held in either book until it holds n.
9. Weights: +50% of NAV split equally across all long-book stocks and -50% split
   equally across all short-book stocks, reset to equal weight every week. Gross
   exposure is 100%; uninvested cash earns nothing.
10. On the first decision date both books start empty, so they are filled with
    the top n and bottom n stocks.

Implementation notes
* The current books are read from ctx.holdings: positive weight = long book,
  negative weight = short book.
* A weekly close is the row of the last session of each calendar week in the
  window. A missing value there is not filled from earlier days. The decision
  date is the latest weekly close (also on the engine's forced initial decision,
  which need not be a week-end).
* "Not already held" in rules 6 and 8 means not in either book after the sells
  and covers of rules 5 and 7. So a name leaving one book can enter the other in
  the same week, and no name is ever in both.
* n is rounded half up. A book holding more than n names is not trimmed.
* lookback = 150 sessions always contains at least 27 weekly closes.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

RS_WEEKS = 27
ENTRY_PCT = 10
LONG_EXIT_PCT = 80
SHORT_EXIT_PCT = 20
LONG_GROSS = 0.50
SHORT_GROSS = 0.50


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "W"
    lookback = 150

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weeks = prices.index.to_period("W")
        weekly = prices.loc[~weeks.duplicated(keep="last")].iloc[-RS_WEEKS:]
        if len(weekly) < RS_WEEKS:
            return {}

        window = weekly.loc[:, weekly.notna().all(axis=0)]
        ratio = window.iloc[-1] / window.mean()
        # Alphabetical first, then a stable sort, so ties stay in ticker order.
        ordered = ratio.sort_index().sort_values(ascending=False, kind="stable")
        names = list(ordered.index)
        total = len(names)
        rank = {t: i for i, t in enumerate(names, start=1)}
        target = (total * ENTRY_PCT + 50) // 100

        long_book = [
            t for t in names
            if ctx.holdings.get(t, 0.0) > 0.0 and 100 * rank[t] <= LONG_EXIT_PCT * total
        ]
        short_book = [
            t for t in names
            if ctx.holdings.get(t, 0.0) < 0.0 and 100 * rank[t] > SHORT_EXIT_PCT * total
        ]
        taken = set(long_book) | set(short_book)

        new_longs = [t for t in names if t not in taken][:max(target - len(long_book), 0)]
        long_book += new_longs
        taken.update(new_longs)
        short_book += [t for t in reversed(names) if t not in taken][:max(target - len(short_book), 0)]

        result = {t: LONG_GROSS / len(long_book) for t in long_book}
        result.update({t: -SHORT_GROSS / len(short_book) for t in short_book})
        return result
