"""Price-based distress proxy long-short on S&P 500 stocks.

Paper: Gao, P., Parsons, C. A. and Shen, J. (2017), "Global Relation between
Financial Distress and Equity Returns", Review of Financial Studies.
doi:10.1093/rfs/hhx060

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time). Rebalance
   at the last session of each month.
2. For each stock with a full 252-session history, compute vol = standard
   deviation of daily returns over the past 252 sessions, and ret12 =
   cumulative return over the past 252 sessions.
3. Rank all eligible stocks cross-sectionally on vol (high = more distressed)
   and on ret12 (low = more distressed), each as a percentile from 0 to 1.
   Distress score = average of the vol percentile and the (1 - ret12 percentile).
4. Long the 10% of stocks with the lowest distress score, equal-weighted,
   totalling +1.0. Short the 10% with the highest score, equal-weighted,
   totalling -1.0. Gross exposure is 2.
5. Hold until the next month-end, then recompute everything. Stocks that leave
   the index are dropped at the next rebalance.

Implementation notes
* "Full 252-session history" = 253 non-missing closes ending at the decision
  date, giving 252 simple daily returns. Stocks with any NaN in that window
  (or a non-positive price) are skipped.
* vol is the sample standard deviation (ddof=1) of the 252 daily returns;
  ret12 = last close / close 252 sessions earlier - 1.
* Percentiles are (rank - 1) / (N - 1) with average ranks for ties, so they
  span exactly 0 to 1.
* Decile size = max(1, floor(0.1 * N)). Ties in the distress score are broken
  by ticker so the result is deterministic.
* If fewer than 50 stocks are eligible, the portfolio holds nothing.
* The engine's forced first decision is not a month-end; the same rules apply.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252          # daily returns in the window
MIN_STOCKS = 50       # minimum eligible stocks to trade
DECILE = 0.10
SIDE_WEIGHT = 1.0


def _percentile(s: pd.Series) -> pd.Series:
    n = len(s)
    return (s.rank(method="average") - 1.0) / (n - 1.0)


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < WINDOW + 1:
            return {}
        window = prices.iloc[-(WINDOW + 1):]
        ok = window.notna().all() & (window > 0).all()
        window = window.loc[:, ok]
        if window.shape[1] < MIN_STOCKS:
            return {}

        rets = window.pct_change().iloc[1:]
        vol = rets.std(ddof=1)
        ret12 = window.iloc[-1] / window.iloc[0] - 1.0
        finite = np.isfinite(vol) & np.isfinite(ret12)
        vol, ret12 = vol[finite], ret12[finite]
        n = len(vol)
        if n < MIN_STOCKS:
            return {}

        score = (_percentile(vol) + (1.0 - _percentile(ret12))) / 2.0
        ranked = pd.DataFrame({"score": score.values, "ticker": score.index.astype(str)})
        ranked = ranked.sort_values(["score", "ticker"], kind="mergesort")
        k = max(1, int(np.floor(DECILE * n)))
        longs = ranked["ticker"].iloc[:k].tolist()
        shorts = ranked["ticker"].iloc[-k:].tolist()

        out: dict[str, float] = {}
        for t in longs:
            out[t] = SIDE_WEIGHT / k
        for t in shorts:
            out[t] = -SIDE_WEIGHT / k
        return out
