"""12-2 winners-minus-losers momentum on S&P 500 stocks.

Paper: Parshavov, N. A., Gryzunova, N. V., Tramova, A. M. and Kiseleva, I. A.
(2026), "Methods of Quantitative Anomaly Analysis and Portfolio Optimization
Based on Fama-French Regression", Research Square (preprint).
doi:10.21203/rs.3.rs-12087890/v1

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date (point-in-time).
2. Decision on the last session of each month.
3. For each stock with enough history, compute the momentum signal as
   close[t-21 sessions] / close[t-252 sessions] - 1. This approximates the
   cumulative return over months t-12 to t-2 and skips the most recent month.
4. Rank all eligible stocks by the signal. The top 20% are winners and the
   bottom 20% are losers.
5. Weights: each winner gets +0.5/N_w and each loser gets -0.5/N_l,
   equal-weighted within each basket, so gross exposure is 1.0 and net
   exposure is 0.
6. Hold for one month, then recompute and rebalance. Stocks with missing
   prices over the lookback are excluded.

Implementation notes
* lookback = 253 sessions: the last row is t, so close[t-21] is row -22 and
  close[t-252] is row -253.
* Eligible stocks have a price on every one of the 253 sessions in the window
  (no NaN) and positive prices at t-21 and t-252. Others are skipped.
* Basket size is k = round(0.2 * N) (half rounded up) with a minimum of 1,
  where N is the number of eligible stocks. With fewer than 2 eligible stocks
  the book is flat.
* Ties in the signal are broken deterministically by ticker (stable sort on
  the alphabetically sorted list).
* The book is rebuilt in full at every decision, including the engine's forced
  first decision, which is usually not a month-end.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP = 21          # sessions skipped (most recent month)
FORMATION = 252    # sessions back to the start of the formation window
QUANTILE = 0.20
SIDE_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = FORMATION + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < FORMATION + 1:
            return {}
        window = prices.iloc[-(FORMATION + 1):]
        complete = window.columns[window.notna().all(axis=0)]
        recent = window[complete].iloc[-(SKIP + 1)]
        start = window[complete].iloc[0]
        valid = (recent > 0) & (start > 0)
        signal = (recent[valid] / start[valid] - 1.0).dropna()
        signal = signal[signal.map(math.isfinite)]

        n = len(signal)
        if n < 2:
            return {}
        k = max(1, int(math.floor(QUANTILE * n + 0.5)))

        ranked = signal.sort_index().sort_values(kind="mergesort")
        losers = list(ranked.index[:k])
        winners = list(ranked.index[-k:])

        out: dict[str, float] = {}
        for t in winners:
            out[str(t)] = SIDE_GROSS / len(winners)
        for t in losers:
            out[str(t)] = -SIDE_GROSS / len(losers)
        return out
