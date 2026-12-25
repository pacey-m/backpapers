"""Daily contrarian long-short in individual stocks.

Paper: Ramiah, V., Mugwagwa, T. and Naughton, T. (2011), "Hot and Cold
Strategies: Australian Evidence", Review of Pacific Basin Financial Markets and
Policies. doi:10.1142/s0219091511002251

Rules (meta.json "rules"):
1. The universe on each decision date is the set of S&P 500 members on that
   date. A stock is eligible if it has a valid adjusted close on both the
   decision date and the previous session.
2. Each session, compute every eligible stock's one-session return: today's
   adjusted close divided by the previous session's adjusted close, minus 1.
3. Rank the eligible stocks by that return. Let n be 10% of the number of
   eligible stocks, rounded down.
4. Buy the n stocks with the lowest returns (losers) in equal weights totalling
   +100% of NAV, so each has weight +1/n.
5. Short the n stocks with the highest returns (winners) in equal weights
   totalling -100% of NAV, so each has weight -1/n.
6. All other stocks have zero weight. Gross exposure is 200% and net exposure
   is zero.
7. Rebalance every session, so the holding period is one session. Trades execute
   at the next session's close.
8. If fewer than 100 stocks are eligible, hold no positions.

Implementation notes
* The engine supplies the point-in-time members as the columns of ``prices``.
  Missing closes are not forward-filled. A valid close is a positive number.
* Stocks are ordered by return, then by ticker name. Losers are the first n of
  that order and winners the last n, so the two baskets never overlap, even
  when returns are tied.
* Each basket totals 100% less a 1e-12 margin, so floating-point rounding cannot
  push gross exposure above 200%.
* Every column gets a target weight each session (zero if not selected). The
  engine sells stocks that have left the index.
* Execution at the next session's close (rule 7) is handled by the engine.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SELECT_DIVISOR = 10          # n = eligible // 10, i.e. 10% rounded down
MIN_ELIGIBLE = 100
BASKET_GROSS = 1.0 - 1e-12   # 100% of NAV per side, with a rounding margin


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 2

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in prices.columns}
        if len(prices) < 2:
            return target

        today = prices.iloc[-1]
        previous = prices.iloc[-2]
        eligible = (today > 0) & (previous > 0)  # False where either is NaN
        returns = today[eligible] / previous[eligible] - 1.0
        if len(returns) < MIN_ELIGIBLE:
            return target

        # Sort by ticker first; the stable sort by return keeps that order on ties.
        ranked = returns.sort_index().sort_values(kind="mergesort")
        n = len(ranked) // SELECT_DIVISOR
        weight = BASKET_GROSS / n

        for ticker in ranked.index[:n]:
            target[ticker] = weight
        for ticker in ranked.index[-n:]:
            target[ticker] = -weight
        return target
