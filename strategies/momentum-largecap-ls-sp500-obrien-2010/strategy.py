"""Large-cap momentum long-short on point-in-time S&P 500 members.

Paper: O'Brien, M. A., Brailsford, T. and Gaunt, C. (2010), "Interaction of
size, book-to-market and momentum effects in Australia", Accounting and
Finance. doi:10.1111/j.1467-629x.2009.00318.x

Rules (meta.json "rules"):
1. At each month-end, take the current S&P 500 members that have a full price
   history over the lookback.
2. For each stock compute the return from the close 126 sessions ago to the
   close 21 sessions ago (6-month momentum, skipping the most recent month).
3. Rank the stocks by this return. Go long the top quintile in equal weights
   summing to +0.5, and short the bottom quintile in equal weights summing to
   -0.5.
4. Hold until the next month-end, when the portfolio is fully re-formed. Gross
   exposure is 1.0 and no cash is invested.

Implementation notes
* "Lookback" is the 127 rows from the close 126 sessions ago up to the decision
  date's close. A stock is eligible only if it has a price in every one of
  those rows; stocks with any missing price in the window are dropped
  (extraction-step note).
* One month = 21 sessions. The close "21 sessions ago" is prices.iloc[-22] and
  the close "126 sessions ago" is prices.iloc[-127].
* Quintile size is floor(N / 5) stocks on each side, where N is the number of
  eligible stocks. Ties are broken deterministically by ticker (stable sort on a
  ticker-sorted series).
* If fewer than 50 stocks are eligible (or the window is shorter than 127
  rows), all weights are zero (extraction-step note).
* The engine's forced first decision is not a month-end; the same rule is
  applied there using the latest close.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION = 126      # sessions back to the start of the formation period
SKIP = 21            # most recent sessions skipped (one month)
QUANTILES = 5        # quintiles
LEG_WEIGHT = 0.5     # long leg sums to +0.5, short leg to -0.5
MIN_STOCKS = 50      # fewer eligible stocks -> no positions


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = FORMATION + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < FORMATION + 1:
            return {}
        window = prices.iloc[-(FORMATION + 1):]
        eligible = window.columns[window.notna().all()]
        start = window.iloc[0][eligible].astype(float)
        end = window.iloc[-(SKIP + 1)][eligible].astype(float)
        start = start[start > 0.0]
        mom = (end[start.index] / start - 1.0)
        mom = mom[np.isfinite(mom.to_numpy())]

        n = len(mom)
        k = n // QUANTILES
        if n < MIN_STOCKS or k == 0:
            return {}

        ranked = mom.sort_index().sort_values(kind="mergesort")
        losers = list(ranked.index[:k])
        winners = list(ranked.index[-k:])

        w_long = LEG_WEIGHT / k
        w_short = -LEG_WEIGHT / k
        out: dict[str, float] = {str(t): float(w_long) for t in winners}
        for t in losers:
            out[str(t)] = float(w_short)
        return out
