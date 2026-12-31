"""Winners-minus-losers momentum factor (30/30) in S&P 500 stocks.

Paper: Artmann, S., Finter, P. and Kempf, A. (2012), "Determinants of Expected
Stock Returns: Large Sample Evidence from the German Market", Journal of
Business Finance & Accounting. doi:10.1111/j.1468-5957.2012.02286.x

Rules (meta.json "rules"):
1. Universe: on each decision date (the last session of each month M), take the
   S&P 500 members on that date that have a price on the decision date and at
   the two month-ends the signal needs.
2. Signal: for each stock, momentum = adjusted close at the last session of
   month M-1 divided by adjusted close at the last session of month M-12, minus
   1. This is the 11-month return from month t-12 to t-2 for holding month
   t = M+1, so the most recent month M is skipped.
3. Ranking: sort the eligible stocks by momentum. The winner group is the top
   30% and the loser group is the bottom 30%, each holding floor(0.30 x N)
   stocks, where N is the number of eligible stocks (the rounding is our
   choice). The middle stocks get zero weight.
4. Weights: equal-weight each group. Each winner gets +1/n and each loser gets
   -1/n, where n is the number of stocks in a group, so the portfolio is +100%
   long and -100% short.
5. Rebalancing: re-form both groups and reset the equal weights at every
   month-end, holding for one month with no overlapping portfolios, filters,
   stops or volatility scaling.

Implementation notes
* A month-end price is the value on the last row of that calendar month. A
  missing value there is not forward-filled: the stock is not eligible.
* The engine's one forced initial decision, before the backtest starts, is not a
  month-end. Its calendar month is treated as month M.
* Ties in momentum are broken by ticker.
* If month M-1 or M-12 is not in the window, or n is 0, nothing is held.
* Weights are shrunk by a factor of (1 - 1e-12) so that floating-point rounding
  cannot push gross exposure above 2.
* lookback = 280 sessions reaches back to the last session of month M-12.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 12
SKIP_MONTHS = 1
GROUP_PERCENT = 30
ROUNDING_GUARD = 1.0 - 1e-12


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        months = prices.index.to_period("M")
        current_month = months[-1]
        end_rows = prices.loc[months == current_month - SKIP_MONTHS]
        start_rows = prices.loc[months == current_month - FORMATION_MONTHS]
        if end_rows.empty or start_rows.empty:
            return {}

        momentum = end_rows.iloc[-1] / start_rows.iloc[-1] - 1.0
        eligible = prices.iloc[-1].notna() & np.isfinite(momentum)
        momentum = momentum[eligible]

        group_size = len(momentum) * GROUP_PERCENT // 100
        if group_size == 0:
            return {}

        # Ticker order first, then a stable sort, so ties are broken by ticker.
        ranked = momentum.sort_index().sort_values(ascending=False, kind="stable")
        weight = ROUNDING_GUARD / group_size

        targets = {ticker: weight for ticker in ranked.index[:group_size]}
        targets.update({ticker: -weight for ticker in ranked.index[-group_size:]})
        return targets
