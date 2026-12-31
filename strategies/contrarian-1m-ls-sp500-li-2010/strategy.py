"""Same-calendar-month seasonality (annual-lag winners minus losers).

Paper: Li, B., Qiu, J. and Wu, Y. (2010), "Momentum and seasonality in Chinese
stock markets", Journal of Money, Investment and Banking 17.

Rules (meta.json "rules"):
1. Universe: at the last session of each month, take the S&P 500 members on that
   date. A stock is eligible if it has a current price and month-end adjusted
   closes at both 12 and 11 month-ends before the decision month-end.
2. Signal: for each eligible stock, compute the single-month return of the
   calendar month 12 months before the coming month, that is
   close(month-end 11 months ago) / close(month-end 12 months ago) - 1, where the
   decision month-end is 0 months ago. No other months enter the signal.
3. Rank the eligible stocks on this return in ascending order and split them into
   ten groups with equal numbers of stocks (group size is the number of eligible
   stocks divided by ten, rounded down).
4. Buy the highest decile and short the lowest decile, equal-weighted within
   each: the long weights sum to +100% of NAV and the short weights to -100%.
5. Hold for one month with no overlapping portfolios, and rebalance to the new
   deciles and equal weights at the next month-end.

Implementation notes
* A month-end close is a stock's last available close within that calendar month.
  Nothing is carried over from one month to another, so a stock with no price in
  either signal month is dropped.
* The current price is the close on the decision date itself.
* At the engine's forced first decision (two sessions before the out-of-sample
  start, not a month-end) the current month stands in for the decision month.
* Ties are broken by ticker: in the ascending ranking, equal returns are ordered
  alphabetically.
* No positions are held until the window has 13 month-ends, or if fewer than ten
  stocks are eligible.
* lookback = 280 sessions always reaches the month-end 12 months back.
* The folder id says "contrarian-1m", but the name and rules describe same-month
  seasonality. This code follows the rules.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

START_LAG = 12  # month-ends back: start of the signal month
END_LAG = 11    # month-ends back: end of the signal month
GROUPS = 10


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < START_LAG + 1:
            return {}

        start = month_end.iloc[-(START_LAG + 1)]
        end = month_end.iloc[-(END_LAG + 1)]
        signal = end / start - 1.0

        has_current = prices.iloc[-1].notna()
        signal = signal[has_current & np.isfinite(signal)]

        size = len(signal) // GROUPS
        if size == 0:
            return {}

        ranked = signal.sort_index().sort_values(kind="stable")
        weight = 1.0 / size
        target = {ticker: -weight for ticker in ranked.index[:size]}
        target.update({ticker: weight for ticker in ranked.index[-size:]})
        return target
