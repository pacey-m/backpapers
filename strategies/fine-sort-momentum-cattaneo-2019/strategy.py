"""Fine-grained 12-2 momentum sort (extreme 2.5% tails).

Paper: Cattaneo, M. D., Crump, R. K., Farrell, M. H. and Schaumburg, E. (2019),
"Characteristic-Sorted Portfolios: Estimation and Inference", The Review of
Economics and Statistics. doi:10.1162/rest_a_00883

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date (point-in-time), using
   adjusted daily closes.
2. Decision date: the last NYSE session of each month.
3. Signal for each stock: 12-2 momentum = close 21 sessions before the decision
   date divided by close 252 sessions before it, minus 1. This approximates the
   return from month t-12 to month t-1 and skips the most recent month. Exclude
   stocks with missing prices in the window.
4. Let n be the number of eligible stocks. Divide the cross-section into J=40
   quantile bins by momentum rank, so each bin holds about 2.5% of stocks. The
   extreme bins correspond to the paper's evaluation points at about +/-1.96
   standard deviations. Set k = max(5, round(n/40)).
5. Long the k stocks with the highest momentum (top bin) with total weight +1.0,
   split equally. Short the k stocks with the lowest momentum (bottom bin) with
   total weight -1.0, split equally. Gross exposure is 2.0 and net is about 0.
6. Hold until the next month-end, then re-rank and rebalance fully. Stocks that
   leave the index while held are handled by the engine's normal data
   availability. Cash is not used.

Implementation notes
* The decision date's close is prices.iloc[-1]; "21 sessions before" is
  iloc[-22] and "252 sessions before" is iloc[-253].
* "Missing prices in the window" is read as any NaN in the last 253 rows
  (from 252 sessions before the decision date up to and including it); such
  stocks are excluded, as are stocks with a non-positive or non-finite signal input.
* Ties in momentum are broken deterministically by ticker (stable sort on a
  ticker-sorted series).
* The extraction notes suggested holding nothing below 80 eligible stocks; the
  rules do not say so, so it is not applied. The only guard is degenerate: if
  n < 2k (the long and short legs would overlap) or the window is shorter than
  253 rows, no positions are held.
* round(n/40) uses Python's round (half to even); the difference only matters
  at exact .5 values.
* The engine's forced first decision is not a month-end; the same rule is
  applied on that date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP = 21          # sessions skipped (most recent month)
FORMATION = 252    # sessions back for the start of the formation window
BINS = 40
MIN_K = 5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < FORMATION + 1:
            return {}
        window = prices.iloc[-(FORMATION + 1):]
        window = window.loc[:, window.notna().all()]
        recent = window.iloc[-(SKIP + 1)]
        start = window.iloc[0]
        valid = (start > 0) & np.isfinite(start) & np.isfinite(recent)
        mom = (recent[valid] / start[valid] - 1.0).astype(float)
        mom = mom[np.isfinite(mom)]

        n = len(mom)
        k = max(MIN_K, int(round(n / BINS)))
        if n < 2 * k:
            return {}

        ranked = mom.sort_index(kind="mergesort").sort_values(kind="mergesort")
        shorts = list(ranked.index[:k])
        longs = list(ranked.index[-k:])

        w = 1.0 / k
        out: dict[str, float] = {str(t): float(w) for t in longs}
        out.update({str(t): float(-w) for t in shorts})
        return out
