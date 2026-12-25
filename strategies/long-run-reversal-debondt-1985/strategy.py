"""Long-run reversal: buy past losers, short past winners.

Paper: De Bondt, W. F. M. and Thaler, R. (1985), "Does the Stock Market
Overreact?", The Journal of Finance. doi:10.2307/2327804

Rules (meta.json "rules"):
1. Decide at the last session of each month, using adjusted daily closes up to
   and including that session.
2. Take each month's close as the last available close of that calendar month.
   The current month-end is month 0.
3. Eligible stocks are the S&P 500 members on the decision date that have a
   valid close at each of the 24 month-ends from month -23 to month 0.
4. For each eligible stock, compute its 23 monthly simple returns between
   consecutive month-ends and add them up. No recent month is skipped.
   Subtracting a common equal-weighted market return each month would not
   change the ranking, so it is omitted.
5. Rank eligible stocks by this sum, breaking ties by ticker. The loser
   portfolio is the 35 stocks with the lowest sums and the winner portfolio is
   the 35 with the highest.
6. Give each loser a weight of +1/35 and each winner a weight of -1/35 (100%
   long, 100% short, gross exposure 2). All other stocks get zero.
7. Re-rank and reset to equal weights at every month-end.
8. If fewer than 70 stocks are eligible, or fewer than 24 month-ends of history
   are available, hold no positions.

Implementation notes
* The columns of ``prices`` are the index members on the decision date, so only
  they are ranked.
* A "valid close" is a non-missing, positive price. Missing month-ends are not
  filled from other months.
* Ties are broken by ticker in one ascending ranking (sum, then ticker): the
  first 35 are the losers and the last 35 are the winners.
* The weight is 1/35 shrunk by a negligible factor so that floating-point
  rounding cannot push gross exposure above 2.
* The engine's one forced initial decision, before the first reported session,
  is not a month-end; there the latest close stands in for month 0.
* lookback = 490 sessions always reaches back to the month -23 month-end.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MONTH_ENDS = 24
BASKET = 35
WEIGHT = (1.0 / BASKET) * (1.0 - 1e-12)


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 490

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < MONTH_ENDS:
            return {}

        window = month_end.iloc[-MONTH_ENDS:]
        eligible = (window > 0.0).all(axis=0)
        closes = window.loc[:, eligible]
        if closes.shape[1] < 2 * BASKET:
            return {}

        values = closes.to_numpy(dtype=float)
        monthly_returns = values[1:] / values[:-1] - 1.0
        scores = pd.Series(monthly_returns.sum(axis=0), index=closes.columns)
        ranked = scores.sort_index().sort_values(kind="stable")

        target = {ticker: WEIGHT for ticker in ranked.index[:BASKET]}
        target.update({ticker: -WEIGHT for ticker in ranked.index[-BASKET:]})
        return target
