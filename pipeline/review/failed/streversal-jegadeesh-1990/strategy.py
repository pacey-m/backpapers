"""Short-term reversal in individual stocks.

Paper: Jegadeesh, N. (1990), "Evidence of Predictable Behavior of Security
Returns", The Journal of Finance 45(3), 881-898.
doi:10.1111/j.1540-6261.1990.tb05110.x

Rules (meta.json "rules"):
1. Decide on the last session of each month.
2. The candidates are the S&P 500 members on the decision date that have an
   adjusted close both on the decision date and on the last session of the
   previous month.
3. For each candidate, the signal is the one-month return: adjusted close on
   the decision date divided by adjusted close on the last session of the
   previous month, minus 1.
4. Rank the candidates by this return. Let n be the number of candidates
   divided by 10, rounded down.
5. Go long the n stocks with the lowest return, each with weight +1.0/n, so the
   long side totals 100% of NAV.
6. Go short the n stocks with the highest return, each with weight -1.0/n, so
   the short side totals 100% of NAV.
7. All other stocks have zero weight. Positions are held until the next
   month-end, when the portfolio is rebuilt. Gross exposure is 200% and net
   exposure is zero.

Implementation notes
* The universe is the index alone, so every column of ``prices`` is a member on
  the decision date.
* The previous month-end is the last row of the window that falls in an earlier
  calendar month than the decision date. A stock missing a close on that row or
  on the decision date is excluded (no forward fill).
* Stocks are ranked once, by return and then by ticker name, so ties are broken
  deterministically and the long and short sides never overlap.
* If n is 0, nothing is held.
* The engine's one forced initial decision is not a month-end. The same
  calculation is applied there: the return from the previous month-end to the
  decision date.
* lookback = 40 sessions always reaches the previous month-end.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

GROUPS = 10


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 40

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        months = prices.index.to_period("M")
        earlier = prices.loc[months < months[-1]]
        if earlier.empty:
            return {}

        returns = prices.iloc[-1] / earlier.iloc[-1] - 1.0
        returns = returns[np.isfinite(returns)]
        n = len(returns) // GROUPS
        if n == 0:
            return {}

        ranked = returns.sort_index().sort_values(kind="stable")
        target = {ticker: 1.0 / n for ticker in ranked.index[:n]}
        target.update({ticker: -1.0 / n for ticker in ranked.index[-n:]})
        return target
