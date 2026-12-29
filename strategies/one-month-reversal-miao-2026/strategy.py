"""One-month reversal with a holding buffer in S&P 500 stocks.

Paper: Miao, X. (2026), "Accessibility-Driven Consensus in Trading Signals: A
Strict Intersection Approach from Global Financial Apps", Modern Economics &
Management Forum 7(6). doi:10.32629/memf.v7i6.5722

Rules (meta.json "rules"):
1. At the last session of each month, take the S&P 500 members on that date as
   the universe (our choice). Use only stocks with a valid adjusted close on
   both this month-end and the previous month-end.
2. For each of these stocks, compute the one-month return: the adjusted close at
   this month-end divided by the adjusted close at the previous month-end,
   minus 1 (calendar-month measurement is our choice). Rank the returns in
   ascending order, so the biggest loser ranks first, and express each rank as a
   fraction of the number of ranked stocks.
3. Entry: buy any stock not already held whose rank fraction is 0.10 or lower
   (the bottom 10%).
4. Exit: keep a held stock while its rank fraction is 0.30 or lower. Sell it
   when it rises above 0.30. Also sell it if it is no longer an index member or
   has no valid return (our choice). Decisions are made only at month-ends (our
   choice).
5. Long only. At each month-end, give all held stocks (retained plus new) equal
   weights that sum to 100% of NAV (our choice). There is no short side and no
   other filter or stop. If no stock is held, stay in cash.

Implementation notes
* The columns of ``prices`` are the index members on the decision date.
* The previous month-end is the last row of an earlier calendar month. Both
  closes are read from their exact rows, with no forward filling. A valid close
  is one that is present and positive.
* Ties in the return are broken by ticker (alphabetical order).
* Held stocks are those with a non-zero weight in ``ctx.holdings``. Every stock
  left out of the returned weights is sold.
* The engine's one forced initial decision, two sessions before OOS_START, is
  not a month-end; there the latest close stands in for this month-end.
* lookback = 30 sessions always reaches back to the previous month-end.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

ENTRY_FRACTION = 0.10
EXIT_FRACTION = 0.30


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        months = prices.index.to_period("M")
        earlier = prices.loc[months < months[-1]]
        if earlier.empty:
            return {}

        current = prices.iloc[-1]
        previous = earlier.iloc[-1]
        valid = (current > 0.0) & (previous > 0.0)
        returns = (current[valid] / previous[valid] - 1.0).sort_index()
        if returns.empty:
            return {}

        fraction = returns.rank(method="first", ascending=True) / len(returns)
        held = [ticker for ticker, weight in ctx.holdings.items() if weight != 0.0]
        entries = fraction <= ENTRY_FRACTION
        retained = fraction.index.isin(held) & (fraction <= EXIT_FRACTION)
        selected = fraction.index[entries | retained]
        if len(selected) == 0:
            return {}

        weight = 1.0 / len(selected)
        return {ticker: weight for ticker in selected}
