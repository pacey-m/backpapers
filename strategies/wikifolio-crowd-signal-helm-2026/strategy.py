"""Nearness to the 52-week high: near-high minus deep-below-high S&P 500 stocks.

Paper: Helm, C. (2026), "How Wise Is the Crowd? Timing and Selection Skill of
Retail Social-Trading Portfolios", Figshare. doi:10.6084/m9.figshare.34781523

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on the decision date. Signals are formed once a
   week, on the last session of each week (the paper samples every fifth trading
   day of its own stocks).
2. For a formation date, measure each stock at the close of the session before
   it: distance = that close divided by the highest close of the 250 sessions
   ending there (that session included), minus 1. A stock needs at least 120
   closes in this window, and a valid price on the measuring session, to be
   ranked.
3. Long group: distance greater than -3%. Short group: distance below -40%. All
   other stocks are not held by that cohort. These are the paper's top and bottom
   buckets, with fixed thresholds rather than ranks.
4. Each cohort is held for about 60 sessions: the portfolio is the average of the
   12 most recent weekly cohorts (this week's and the 11 before it), each with
   1/12 of capital (our choice of overlapping cohorts).
5. Within a cohort, the long group is equal-weighted to a total of +100% and the
   short group equal-weighted to a total of -100%. If either group is empty, that
   cohort holds nothing, and its 1/12 stays in cash (our choice).
6. Each stock's target weight is the sum of its weights over the 12 cohorts
   divided by 12, so opposite positions net out. Orders fill at the close of the
   session after the decision date.

Implementation notes
* Formation dates are the decision date plus the last session of each of the 11
  preceding calendar weeks, taken from the price index. (On the engine's forced
  initial decision, which need not be a week-end, the decision date stands in for
  this week's formation date.)
* Only current members with a price on the decision date are ranked, in every
  cohort.
* The sum is always divided by 12, including when some cohorts are empty or lack
  history.
* lookback = 320 sessions covers the oldest formation date (at most about 55
  sessions back), the one-session lag and the 250-session window.
* Weights are shrunk by one part in a billion, only so that floating-point
  rounding cannot push gross exposure above 2.
* The order timing in rule 6 is handled by the engine.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

COHORTS = 12
HIGH_WINDOW = 250
MIN_CLOSES = 120
LONG_ABOVE = -0.03
SHORT_BELOW = -0.40
ROUNDING_GUARD = 1.0 - 1e-9


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "W"
    lookback = 320

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        members = prices.loc[:, prices.iloc[-1].notna()]

        # Row numbers of the formation dates: earlier week-ends, then today.
        weeks = prices.index.to_period("W")
        week_last = pd.Series(np.arange(len(prices)), index=weeks).groupby(level=0).max()
        earlier = week_last[week_last.index < weeks[-1]].iloc[-(COHORTS - 1):]
        formation_rows = [int(row) for row in earlier] + [len(prices) - 1]

        total = pd.Series(0.0, index=members.columns)
        for row in formation_rows:
            if row < 1:
                continue
            # The window ends at the session before the formation date (row - 1).
            window = members.iloc[max(0, row - HIGH_WINDOW):row]
            close = window.iloc[-1]
            distance = close / window.max() - 1.0
            ranked = (window.count() >= MIN_CLOSES) & close.notna()
            longs = ranked & (distance > LONG_ABOVE)
            shorts = ranked & (distance < SHORT_BELOW)
            n_long = int(longs.sum())
            n_short = int(shorts.sum())
            if n_long == 0 or n_short == 0:
                continue
            total = total + longs.astype(float) / n_long - shorts.astype(float) / n_short

        target = total / COHORTS * ROUNDING_GUARD
        return {ticker: float(weight) for ticker, weight in target.items() if weight != 0.0}
