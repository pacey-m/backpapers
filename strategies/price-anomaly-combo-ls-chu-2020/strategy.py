"""Gross-return-weighted 11-1-1 momentum deciles (S&P 500, long-short).

Paper: Chu, Y., Hirshleifer, D. A. and Ma, L. (2020), "The Causal Effect of
Limits to Arbitrage on Asset Pricing Anomalies", The Journal of Finance.
doi:10.1111/jofi.12947

Rules (meta.json "rules"):
1. At the last session of each month, take the S&P 500 members on that date that
   have adjusted closes at the current month-end and at the month-ends 1 and 12
   months earlier (requiring complete data is our choice).
2. For each stock, compute the ranking return as the compounded return over the
   11 months t-12 to t-2, where t is the coming holding month: the adjusted close
   at the month-end 1 month before the decision date divided by the adjusted
   close at the month-end 12 months before it, minus 1. The latest month is
   skipped.
3. Sort the eligible stocks by the ranking return into deciles. The long leg is
   the decile with the highest returns and the short leg the decile with the
   lowest, each holding the number of eligible stocks divided by 10, rounded down
   (the rounding is our choice).
4. Within each leg, weight each stock in proportion to its gross return in the
   latest month (month t-1): the current month-end adjusted close divided by the
   previous month-end adjusted close. Scale the long leg to sum to +100% of NAV
   and the short leg to -100% of NAV (the 100% size per leg is our choice,
   matching a long-minus-short return).
5. Hold the positions for one month (month t) and form both legs again at the
   next month-end. All stocks outside the two deciles have zero weight.

Implementation notes
* A month-end close is the close on the last session of each calendar month in
  the window (that row itself, so a missing price there is not filled from an
  earlier day). The decision date is the latest "month-end" row. The engine's one
  forced initial decision is not a month-end; there the latest close stands in
  for it.
* Ties in the ranking return are broken by ticker.
* If there are fewer than 13 month-end rows, or fewer than 10 eligible stocks,
  nothing is held.
* Each leg is scaled by a factor a hair below 1 so that floating-point rounding
  cannot push gross exposure above the engine's limit of 2.
* lookback = 300 sessions (about 14 months) always contains the 13 month-ends.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 12        # ranking return starts 12 month-ends before the decision
SKIP_MONTHS = 1              # ranking return ends 1 month-end before the decision
N_DECILES = 10
LEG_SIZE = 1.0 - 1e-9        # 100% of NAV per leg


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).tail(1)
        if len(month_end) < FORMATION_MONTHS + 1:
            return {}

        current = month_end.iloc[-1]
        previous = month_end.iloc[-1 - SKIP_MONTHS]
        start = month_end.iloc[-1 - FORMATION_MONTHS]
        complete = current.notna() & previous.notna() & start.notna()

        ranking = previous[complete] / start[complete] - 1.0
        ranking = ranking.sort_index().sort_values(kind="stable")
        size = len(ranking) // N_DECILES
        if size < 1:
            return {}

        gross_return = current / previous
        winners = gross_return[ranking.index[-size:]]
        losers = gross_return[ranking.index[:size]]
        long_leg = winners / winners.sum() * LEG_SIZE
        short_leg = losers / losers.sum() * -LEG_SIZE

        target = {ticker: float(weight) for ticker, weight in long_leg.items()}
        target.update({ticker: float(weight) for ticker, weight in short_leg.items()})
        return target
