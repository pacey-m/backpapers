"""Overconfidence-driven momentum long-short on S&P 500 stocks.

Paper: Daniel, K. and Hirshleifer, D. A. (2015), "Overconfident Investors,
Predictable Returns, and Excessive Trading", The Journal of Economic
Perspectives 29(4), 61-88. doi:10.1257/jep.29.4.61

Rules (meta.json "rules"):
1. Universe: on the last session of each month, take the stocks that are S&P 500
   members on that date. A stock is eligible if it has an adjusted close on the
   decision date and at the month-ends 1 and 12 months before it.
2. Signal: for each eligible stock, take the adjusted close at the month-end 1
   month before the decision date, divide it by the adjusted close at the
   month-end 12 months before the decision date, and subtract 1. This is a
   12-month formation window with the latest month skipped (the skip is our
   choice).
3. Split the eligible stocks by the sign of the signal. Winners are all stocks
   with a signal above zero (price rose) and losers are all stocks with a signal
   below zero (price fell). A stock with a signal of exactly zero is not held.
   There are no rank cutoffs, so the number of stocks on each side changes from
   month to month.
4. Build a zero-investment portfolio: +100% of NAV spread equally over the
   winners and -100% of NAV spread equally over the losers (equal weighting is
   our choice), for gross exposure of 200% and zero net dollar exposure. If
   either side is empty, hold nothing (our choice).
5. Re-form both groups and reset the weights at every month-end, holding the
   positions until the next one (monthly formation with no overlapping
   portfolios; for the momentum portfolio this is our choice). Stocks that are no
   longer in either group get zero weight.

Implementation notes
* The members on the decision date are the columns of ``prices``.
* A month-end is the last session of a calendar month in the window. The whole
  row of that session is used, so a stock with no close on that day is not
  eligible (an earlier close in the month is not substituted).
* The engine's one forced initial decision is not a month-end; there the
  decision date's close is the current observation, and the month-ends 1 and 12
  months before are those of the earlier calendar months.
* Both sides are scaled by a factor a hair below 1 so that floating-point
  rounding cannot push gross exposure above 200%.
* The extraction notes suggest holding nothing when fewer than 100 stocks are
  eligible. meta.rules has no such filter, so it is not applied.
* lookback = 280 sessions always contains the month-end 12 months back.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP_MONTHS = 1
FORMATION_MONTHS = 12
SIDE_EXPOSURE = 1.0
ROUNDING_SCALE = 1.0 - 1e-9


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).tail(1)
        if len(month_end) < FORMATION_MONTHS + 1:
            return {}

        current = month_end.iloc[-1]
        recent = month_end.iloc[-1 - SKIP_MONTHS]
        past = month_end.iloc[-1 - FORMATION_MONTHS]

        eligible = current.notna() & recent.notna() & past.notna()
        signal = recent[eligible] / past[eligible] - 1.0

        winners = signal.index[signal > 0.0]
        losers = signal.index[signal < 0.0]
        if len(winners) == 0 or len(losers) == 0:
            return {}

        long_weight = float(SIDE_EXPOSURE * ROUNDING_SCALE / len(winners))
        short_weight = float(-SIDE_EXPOSURE * ROUNDING_SCALE / len(losers))

        target = {ticker: long_weight for ticker in winners}
        target.update({ticker: short_weight for ticker in losers})
        return target
