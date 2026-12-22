"""Momentum plus price-based value long-short on S&P 500 stocks.

Paper: Li, J. (2017), "Explaining Momentum and Value Simultaneously",
Management Science. doi:10.1287/mnsc.2017.2735

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each month-end decision date, using
   adjusted daily closes.
2. Momentum signal M: the total return from 252 sessions ago to 21 sessions ago
   (12-1 months, skipping the latest month).
3. Value proxy V: the negative of the total return from 504 sessions ago to 252
   sessions ago, i.e. long-term past losers score high. If fewer than 504
   sessions are available for a stock, use all available history back to 480
   sessions and skip stocks with less than that.
4. Rank all eligible stocks cross-sectionally on M and on V (percentile ranks
   0 to 1). The score is the average of the two percentile ranks.
5. Go long the top 10% of stocks by score, equal-weighted, with total long
   weight 1.0. Go short the bottom 10%, equal-weighted, with total short weight
   1.0. Gross exposure is 2.0 and net exposure is 0.
6. Rebalance on the last session of each month. Trades execute at the next
   session's close. Stocks without a valid price on the decision date are
   excluded.

Implementation notes
* Positional offsets on each stock's close series (t = last row):
  M = P[t-21] / P[t-252] - 1 and V = -(P[start] / P[t-252] ... reversed), i.e.
  V = -(P[t-252] / P[start] - 1), where start is 504 sessions back or, if the
  window or the stock's history is shorter, the stock's earliest price in the
  window. A stock is eligible only if start is at least 480 sessions back.
  Following rule 3 literally, the start date is moved (not rescaled) when 504
  sessions are not available; the extraction note's "proportional offsets"
  idea is not used because the rules do not say so.
* lookback = 500 sessions (the index data's practical limit), so the value
  window in practice runs from 499 sessions ago (or the stock's first price,
  if that is at least 480 sessions back) to 252 sessions ago.
* Eligible stocks need finite, positive prices at t, t-21, t-252 and start.
* Percentile ranks are (rank - 1) / (N - 1) with average ranks for ties,
  giving 0 to 1. The decile size is floor(10% of eligible stocks), at least 1.
  Ties in the score are broken by ticker (alphabetical) for determinism.
* With too few rows or too few eligible stocks the portfolio is flat ({}).
* The engine's forced first decision is not a month-end; the same rule is
  applied there on the latest close.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP = 21
MOM_START = 252
VALUE_START = 504
MIN_VALUE_START = 480
DECILE = 0.10
SIDE_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        n_rows = len(prices)
        if n_rows <= MIN_VALUE_START:
            return {}

        arr = prices.to_numpy(dtype=float)
        last = n_rows - 1
        valid = np.isfinite(arr) & (arr > 0.0)
        has_any = valid.any(axis=0)
        first = valid.argmax(axis=0)
        start = np.maximum(first, last - VALUE_START)
        cols = np.arange(arr.shape[1])

        p_t = arr[last]
        p_skip = arr[last - SKIP]
        p_mom = arr[last - MOM_START]
        p_old = arr[start, cols]

        eligible = (
            has_any
            & (last - start >= MIN_VALUE_START)
            & valid[last]
            & valid[last - SKIP]
            & valid[last - MOM_START]
            & valid[start, cols]
        )
        if eligible.sum() < 2:
            return {}

        tickers = prices.columns[eligible]
        mom = pd.Series(p_skip[eligible] / p_mom[eligible] - 1.0, index=tickers)
        val = pd.Series(-(p_mom[eligible] / p_old[eligible] - 1.0), index=tickers)

        n = len(tickers)
        mom_rank = (mom.rank(method="average") - 1.0) / (n - 1)
        val_rank = (val.rank(method="average") - 1.0) / (n - 1)
        score = (mom_rank + val_rank) / 2.0

        k = max(1, int(np.floor(n * DECILE)))
        if 2 * k > n:
            return {}

        table = pd.DataFrame({"ticker": [str(t) for t in tickers], "score": score.to_numpy()})
        longs = table.sort_values(["score", "ticker"], ascending=[False, True])["ticker"].iloc[:k]
        shorts = table.sort_values(["score", "ticker"], ascending=[True, True])["ticker"].iloc[:k]

        w = SIDE_WEIGHT / k
        out: dict[str, float] = {t: float(w) for t in longs}
        for t in shorts:
            out[t] = float(-w)
        return out
