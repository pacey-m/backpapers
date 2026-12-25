"""Firm age: recently listed versus seasoned S&P 500 stocks.

Paper: Barry, C. B. and Brown, S. J. (1984), "Differential information and the
small firm effect", Journal of Financial Economics 13(2), 283-294.
doi:10.1016/0304-405x(84)90026-6

Rules (meta.json "rules"):
1. Decide on the last session of each month, using the adjusted daily closes of
   the S&P 500 members on that date.
2. Define the data start as the first session in the available price window on
   which at least 300 stocks have a closing price. Count all window positions
   from that session.
3. For each current member with a closing price on the decision date, find the
   position of its first closing price in the window.
4. A stock is 'young' if its first closing price is more than 20 sessions after
   the data start, meaning it began trading inside the window. The window is at
   most about 700 sessions, so this means listed within roughly the last 2.8
   years, or less early in the backtest.
5. Every other current member with a closing price on the decision date is
   'seasoned'.
6. Long leg: hold all young stocks in equal weights totalling +50% of NAV, with
   no single stock above +5% of NAV. If the cap binds, the unallocated part of
   the long leg stays in cash.
7. Short leg: hold all seasoned stocks short in equal weights, with the total
   short exposure equal to the total long exposure actually held (at most -50%
   of NAV).
8. If there are fewer than 5 young stocks, hold no positions until the next
   month-end.
9. Weights are reset to these targets at every month-end. The rest of the capital
   stays in cash.

Implementation notes
* lookback = 500 sessions. Rule 4 allows a window of "at most about 700", but the
  engine's index price history (from 2016) limits an index universe's lookback to
  about 500. 'Young' therefore means listed within roughly the last 1.9 years,
  not 2.8.
* A stock's age comes from its column's first price within the window. This
  assumes the engine supplies each current member's full price history in the
  window, not only the prices since it joined the index.
* A first price before the data start counts as seasoned. Later gaps in a series
  do not affect age.
* If no row has 300 priced stocks, or there are no seasoned stocks to short,
  no positions are held.
* The engine's one forced initial decision, which is not a month-end, applies the
  same rules to the latest close.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_STOCKS_AT_START = 300
YOUNG_AFTER_SESSIONS = 20
MIN_YOUNG = 5
LEG_EXPOSURE = 0.50
MAX_LONG_WEIGHT = 0.05


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        priced = prices.notna().to_numpy()
        full_rows = np.flatnonzero(priced.sum(axis=1) >= MIN_STOCKS_AT_START)
        if full_rows.size == 0:
            return {}
        data_start = int(full_rows[0])

        current = priced[-1]
        # Row of each column's first closing price, counted from the data start.
        first_position = priced.argmax(axis=0) - data_start
        is_young = current & (first_position > YOUNG_AFTER_SESSIONS)
        young = list(prices.columns[is_young])
        seasoned = list(prices.columns[current & ~is_young])

        if len(young) < MIN_YOUNG or not seasoned:
            return {}

        long_weight = min(LEG_EXPOSURE / len(young), MAX_LONG_WEIGHT)
        short_weight = -long_weight * len(young) / len(seasoned)

        targets = {ticker: float(long_weight) for ticker in young}
        targets.update({ticker: float(short_weight) for ticker in seasoned})
        return targets
