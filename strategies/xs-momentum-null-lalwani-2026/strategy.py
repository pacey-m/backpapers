"""Cross-sectional momentum re-test (Indian null-results catalogue), on S&P 500 members.

Paper: Lalwani, A. (2026), "Beat the Drift, Not Zero: A Catalogue of Null
Results for End-of-Day Trading Signals on the National Stock Exchange of
India", Zenodo working paper. doi:10.5281/zenodo.25542745

Rules (meta.json "rules"):
1. Decision date: the last NYSE session of each month. Universe: that day's
   S&P 500 members (point in time).
2. For each stock compute the return from the close 252 sessions before the
   decision date to the close 21 sessions before it (12-1 month momentum,
   skipping the latest month). Drop stocks with missing prices in that window.
3. Rank the stocks by this return. Go long the top 10% (decile) in equal
   weights summing to +1.0, and short the bottom 10% in equal weights summing
   to -1.0.
4. Gross exposure is 2.0 and net exposure is about 0. There is no cash buffer
   and no other filter.
5. Rebalance fully to the new target weights each month; positions that leave
   the deciles are closed.

Implementation notes
* The decision date's close is prices.iloc[-1], so "the close k sessions before"
  is prices.iloc[-1 - k]: the start is iloc[-253] and the end is iloc[-22].
  253 rows are needed; lookback = 260.
* "Missing prices in that window" is read as any NaN (or non-positive price)
  between those two closes, inclusive. Stocks with fewer than 253 sessions of
  history therefore drop out automatically.
* Decile size per side is round(10% of the ranked stocks), at least 5. If there
  are too few stocks for two non-overlapping sides, the portfolio is flat.
* Ties are broken deterministically by ticker (stable sort on ticker-sorted
  data). Returning the full target dict closes every position not in a decile.
* The engine's forced first decision (not a month-end) uses the same rule on
  its latest close.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

START_LAG = 252   # sessions before the decision date: start of the window
END_LAG = 21      # sessions before the decision date: end of the window (skip month)
DECILE = 0.10
MIN_PER_SIDE = 5
SIDE_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < START_LAG + 1:
            return {}
        window = prices.iloc[-1 - START_LAG: len(prices) - END_LAG]
        valid = window.notna().all() & (window > 0).all()
        window = window.loc[:, valid]
        if window.shape[1] == 0:
            return {}

        mom = (window.iloc[-1] / window.iloc[0] - 1.0).astype(float)
        mom = mom[mom.notna()]
        n = len(mom)
        k = max(MIN_PER_SIDE, int(round(DECILE * n)))
        if 2 * k > n:
            return {}

        ranked = mom.sort_index().sort_values(kind="mergesort")
        shorts = list(ranked.index[:k])
        longs = list(ranked.index[-k:])

        out: dict[str, float] = {}
        for t in longs:
            out[str(t)] = SIDE_WEIGHT / k
        for t in shorts:
            out[str(t)] = -SIDE_WEIGHT / k
        return out
