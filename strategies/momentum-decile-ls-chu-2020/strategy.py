"""Momentum decile long-short (11-1-1, gross-return weighted) on S&P 500 stocks.

Paper: Chu, Y., Hirshleifer, D. A. and Ma, L. (2020), "The Causal Effect of
Limits to Arbitrage on Asset Pricing Anomalies", The Journal of Finance.
doi:10.1111/jofi.12947

Rules (meta.json "rules"):
1. On the last session of each month, take the S&P 500 members as of that date
   and form an 11-1-1 momentum portfolio from them (the use of S&P 500 members
   is our choice).
2. Using month-end adjusted closes (the last session of each calendar month),
   compute each member's ranking return as the close at the previous month-end
   divided by the close at the month-end 12 months before the decision date,
   minus 1. This is the 11-month compounded return over months t-12 to t-2,
   where t is the coming holding month. Members lacking a close at any of the
   month-ends 12 months ago, 1 month ago or today are left out (our choice).
3. Rank the eligible members by ranking return and split them into deciles. The
   long leg is the highest decile and the short leg the lowest; each holds
   floor(N/10) stocks, where N is the number of eligible members, with ties
   broken by ticker order (our choice for the count and ties).
4. Within each leg, weight each stock in proportion to its gross return over the
   month just ended (today's month-end close divided by the previous month-end
   close), which is the month skipped by the ranking.
5. Scale the long leg to weights summing to +100% of NAV and the short leg to
   weights summing to -100% of NAV, so the portfolio is the winner-minus-loser
   spread (gross exposure 200%). All other stocks have zero weight (the 100%
   size of each leg is our choice of scale for the return spread).
6. Hold the portfolio for one month and rebuild it at the next month-end, with
   no stops, filters or volatility scaling.

Implementation notes
* A month-end close is the price on the last session of each calendar month in
  the window. The row is taken as it is, so a missing price is never filled from
  an earlier day.
* A close must be finite and positive to count.
* Ties: stocks are sorted by (ranking return, ticker) in ascending order. The
  first floor(N/10) are short and the last floor(N/10) are long.
* Each leg is scaled a hair (1e-12) below 100% so that floating-point rounding
  cannot push gross exposure above 2.
* The engine's one forced initial decision, before OOS_START, is not a
  month-end. There the latest close stands in for the current month-end close.
* Nothing is held if there are fewer than 13 month-end rows or fewer than 10
  eligible stocks.
* lookback = 300 sessions always contains the 13 month-ends needed.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 12  # ranking return starts at month-end m-12
SKIP_MONTHS = 1        # and ends at month-end m-1
DECILES = 10
LEG_SIZE = 1.0 - 1e-12


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month = prices.index.to_period("M")
        month_end = prices.loc[~month.duplicated(keep="last")]
        if len(month_end) < FORMATION_MONTHS + 1:
            return {}

        start = month_end.iloc[-1 - FORMATION_MONTHS].to_numpy(dtype=float)
        previous = month_end.iloc[-1 - SKIP_MONTHS].to_numpy(dtype=float)
        current = month_end.iloc[-1].to_numpy(dtype=float)

        eligible = np.ones(len(prices.columns), dtype=bool)
        for closes in (start, previous, current):
            eligible &= np.isfinite(closes) & (closes > 0.0)

        tickers = np.array([str(t) for t in prices.columns])[eligible]
        count = len(tickers) // DECILES
        if count < 1:
            return {}

        ranking = previous[eligible] / start[eligible] - 1.0
        gross_return = current[eligible] / previous[eligible]
        order = np.lexsort((tickers, ranking))  # by ranking return, then ticker

        weights: dict[str, float] = {}
        for members, side in ((order[-count:], LEG_SIZE), (order[:count], -LEG_SIZE)):
            shares = gross_return[members] / gross_return[members].sum()
            for i, share in zip(members, shares):
                weights[str(tickers[i])] = float(side * share)
        return weights
