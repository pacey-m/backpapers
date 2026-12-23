"""Winners-minus-losers momentum on point-in-time S&P 500 members
(the tradable counterpart of a scaled ICAPM).

Paper: Maio, P. F. (2012), "Intertemporal CAPM with Conditioning Variables",
Management Science. doi:10.1287/mnsc.1120.1557

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date, as given by the
   engine's point-in-time index data.
2. Decide on the last session of each month. For each stock compute the return
   from the close 252 sessions earlier to the close 21 sessions earlier (the
   12-1 month momentum, skipping the latest month). Drop stocks with missing
   prices in that window.
3. Rank the stocks by this return. Go long the top 10% and short the bottom
   10%, with equal weights within each leg.
4. Long leg weights sum to +1.0 and short leg weights sum to -1.0, so gross
   exposure is 2.0 and net exposure is 0.
5. Hold until the next month-end rebalance, then recompute and replace all
   positions. No stop-loss or other filters.

Implementation notes
* With the decision date's close as the last row (index -1), "the close 252
  sessions earlier" is row -253 and "the close 21 sessions earlier" is row -22.
  lookback = 260 so at least 253 rows are available.
* "Missing prices in that window" is read as: any NaN in rows -253 to -22
  inclusive. Stocks with a non-positive start price are also dropped (the
  return is undefined).
* Each leg holds floor(10% of the eligible stocks), at least one stock.
  Ties are broken deterministically by ticker.
* Per the extraction notes, if fewer than 50 stocks are eligible the strategy
  holds nothing (with ~500 S&P 500 members this never binds in practice).
* The engine's forced first decision is not a month-end; the same computation
  is applied there.
* Returning a full weight dict at each rebalance replaces all positions; stocks
  not named get weight 0 (closed).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_GAP = 252      # sessions back for the start of the momentum window
SKIP = 21           # sessions back for the end of the momentum window
DECILE = 0.10
MIN_ELIGIBLE = 50
LEG_GROSS = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < LONG_GAP + 1:
            return {}
        window = prices.iloc[-(LONG_GAP + 1):-SKIP]
        complete = window.notna().all(axis=0)
        start = window.iloc[0]
        end = window.iloc[-1]
        valid = complete & (start > 0)
        mom = (end[valid] / start[valid] - 1.0)
        mom = mom[np.isfinite(mom.to_numpy(dtype=float))]

        n = len(mom)
        if n < MIN_ELIGIBLE:
            return {}
        k = max(1, int(n * DECILE))

        items = [(str(t), float(r)) for t, r in mom.items()]
        winners = sorted(items, key=lambda x: (-x[1], x[0]))[:k]
        losers = sorted(items, key=lambda x: (x[1], x[0]))[:k]

        w: dict[str, float] = {}
        for t, _ in winners:
            w[t] = LEG_GROSS / k
        for t, _ in losers:
            w[t] = -LEG_GROSS / k
        return w
