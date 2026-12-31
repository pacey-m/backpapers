"""Long-formation contrarian: buy past losers, short past winners.

Paper: Hsieh, H.-H. and Hodnett, K. (2011), "Tests of the Overreaction Hypothesis
and the Timing of Mean Reversals on the JSE Securities Exchange (JSE): the Case
of South Africa", Journal of Applied Finance and Banking 1(1), 107-130.
https://www.econstor.eu/bitstream/10419/49035/1/665966563.pdf

Rules (meta.json "rules"):
1. On the last session of each month, take the S&P 500 members on that date that
   have an adjusted close both on that date and on the last session of the month
   24 months earlier.
2. For each of these stocks compute the past return as (adjusted close at this
   month-end) / (adjusted close at the month-end 24 months earlier) - 1, with no
   month skipped. The authors' main version uses 60 months; 24 months is our
   choice, forced by the available price history.
3. Rank the stocks by this return. The loser portfolio is the 20 stocks with the
   lowest returns and the winner portfolio is the 20 with the highest.
4. Buy the losers in equal weights totalling +100% of NAV (+5% each) and short
   the winners in equal weights totalling -100% of NAV (-5% each), so that the
   long and short sides are equal in size.
5. Form both portfolios afresh at every month-end and reset the weights, holding
   them until the next month-end. There is no market-timing filter, stop or
   volatility scaling.

Implementation notes
* The earlier month-end close is the value on the last row of that calendar month.
  A stock with no price on that row or on the decision date is dropped; an older
  close is never carried forward.
* If the month 24 months back is not in the window, or fewer than 40 stocks are
  eligible, hold nothing. No shorter formation period is used.
* Ties in the past return are broken by ticker name (alphabetical first).
* The engine's one forced initial decision need not be a month-end; there the
  latest close stands in for the current month-end close.
* lookback = 510 sessions covers the 25 month-ends from t-24 months to t
  (at most about 506 rows).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 24
BASKET_SIZE = 20
SIDE_WEIGHT = 1.0
MIN_ELIGIBLE = 2 * BASKET_SIZE


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 510

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        months = prices.index.to_period("M")
        formation_month = prices.loc[months == months[-1] - FORMATION_MONTHS]
        if formation_month.empty:
            return {}

        past = prices.iloc[-1] / formation_month.iloc[-1] - 1.0
        past = past.replace([np.inf, -np.inf], np.nan).dropna().sort_index()
        if len(past) < MIN_ELIGIBLE:
            return {}

        # Stable sorts on an alphabetical index break ties by ticker.
        losers = past.sort_values(kind="stable").index[:BASKET_SIZE]
        winners = (-past.drop(losers)).sort_values(kind="stable").index[:BASKET_SIZE]

        stock_weight = SIDE_WEIGHT / BASKET_SIZE
        target = {ticker: stock_weight for ticker in losers}
        target.update({ticker: -stock_weight for ticker in winners})
        return target
