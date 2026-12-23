"""Cross-sectional momentum long-short on point-in-time S&P 500 members.

Paper: Muller, C. and Ward, M. (2013), "Style-based effects on the Johannesburg
Stock Exchange: A graphical time-series approach", Investment Analysts Journal.
doi:10.1080/10293523.2013.11082552

Rules (meta.json "rules"):
1. At each month-end, take the S&P 500 members on that date and keep stocks with
   at least 252 sessions of price history.
2. Compute each stock's momentum as the adjusted close 21 sessions ago divided by
   the adjusted close 252 sessions ago, minus 1 (12-1 month return, skipping the
   latest month).
3. Rank stocks by momentum. Go long the top 20% (quintile) with equal weights
   summing to +0.5 and short the bottom 20% with equal weights summing to -0.5.
4. Gross exposure is 1.0 and net exposure is 0. Hold until the next month-end,
   then recompute and rebalance fully.

Implementation notes
* The members are the columns of ``prices`` on the decision date t (the last row).
* "At least 252 sessions of history" is read as: the stock has a valid price on
  t, 21 sessions before t (row -22) and 252 sessions before t (row -253). Stocks
  missing any of these, or whose momentum is not finite, are skipped.
* Quintile size k = floor(N * 0.2), at least 1, where N is the number of eligible
  stocks. With fewer than 2 eligible stocks the portfolio is flat.
* Ties in momentum are broken by ticker (alphabetical) so the result is
  deterministic.
* The engine's one forced initial decision (not a month-end) applies the same
  rule to the latest close. If the window has fewer than 253 rows, hold nothing.
* lookback = 260 sessions contains the 253 rows needed.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_DAYS = 252
SKIP_DAYS = 21
QUANTILE = 0.20
SIDE_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < LONG_DAYS + 1:
            return {}
        now = prices.iloc[-1]
        recent = prices.iloc[-1 - SKIP_DAYS]
        old = prices.iloc[-1 - LONG_DAYS]
        valid = now.notna() & recent.notna() & old.notna() & (old > 0)
        mom = (recent[valid] / old[valid] - 1.0).astype(float)
        mom = mom[np.isfinite(mom.to_numpy())]

        n = len(mom)
        if n < 2:
            return {}
        k = max(1, int(math.floor(n * QUANTILE)))

        table = pd.DataFrame({"mom": mom.to_numpy(), "ticker": [str(t) for t in mom.index]})
        top = table.sort_values(["mom", "ticker"], ascending=[False, True]).head(k)
        bottom = table.sort_values(["mom", "ticker"], ascending=[True, True]).head(k)

        out: dict[str, float] = {}
        for t in bottom["ticker"]:
            out[t] = -SIDE_WEIGHT / k
        for t in top["ticker"]:
            out[t] = SIDE_WEIGHT / k
        return out
