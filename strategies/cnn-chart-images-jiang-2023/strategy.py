"""2-12 momentum decile spread (price-trend benchmark).

Paper: Jiang, J., Kelly, B. and Xiu, D. (2023), "(Re-)Imag(in)ing Price
Trends", The Journal of Finance 78(6), 3193-3249. doi:10.1111/jofi.13268

Rules (meta.json "rules"):
1. On the last session of each month, take the S&P 500 members as of that date
   (our choice of universe) and rebalance; the positions are held until the next
   month-end.
2. For each member, compute 2-12 momentum from month-end adjusted closes: the
   close at the previous month-end divided by the close at the month-end 12
   months before the decision date, minus 1. This is the return over months 2 to
   12 and leaves out the most recent month. Stocks lacking either price, or
   without a price on the decision date, are left out (our choice).
3. Rank the eligible stocks on this value and split them into ten equal-sized
   decile groups; each extreme group holds floor(N/10) of the N eligible stocks
   (our choice for the rounding).
4. Go long the top decile (highest momentum) and short the bottom decile (lowest
   momentum), equally weighted within each side: each long stock gets +1/n and
   each short stock -1/n, so the long side is 100% and the short side 100% of
   NAV. No other filter, scaling or stop.

Implementation notes
* A month-end close is the last available close within that calendar month.
  Prices are never carried over from an earlier month. With the decision date in
  month t, the signal is P(month t-1) / P(month t-12) - 1.
* The engine's forced first decision is not a month-end; the same formula is
  applied, counting months from the decision date's calendar month.
* Ties are broken by ticker: among equal values, the ticker later in
  alphabetical order ranks higher.
* If fewer than 10 stocks are eligible, nothing is held.
* Each side is shrunk by one part in 10^12 so that floating-point summation
  cannot push gross exposure above 2.
* lookback = 280 sessions (about 13 months) reaches the month-end 12 months back.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 12
SKIP_MONTHS = 1
DECILES = 10
SIDE_GROSS = 1.0 - 1e-12


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) <= FORMATION_MONTHS:
            return {}

        recent = month_end.iloc[-1 - SKIP_MONTHS]
        base = month_end.iloc[-1 - FORMATION_MONTHS]
        momentum = recent / base - 1.0

        eligible = prices.iloc[-1].notna() & np.isfinite(momentum)
        momentum = momentum[eligible]

        count = len(momentum) // DECILES
        if count < 1:
            return {}

        ranked = momentum.sort_index().sort_values(kind="stable")
        weight = SIDE_GROSS / count

        target = {ticker: -weight for ticker in ranked.index[:count]}
        target.update({ticker: weight for ticker in ranked.index[-count:]})
        return target
