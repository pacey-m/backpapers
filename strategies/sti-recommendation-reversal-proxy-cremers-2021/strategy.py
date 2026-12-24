"""Overreaction reversal proxy for short-term-institution recommendation mispricing.

Paper: Cremers, M., Pareek, A. and Sautner, Z. (2021), "Short-Term Institutions,
Analyst Recommendations, and Mispricing: The Role of Higher Order Beliefs",
Journal of Accounting Research. doi:10.1111/1475-679x.12352

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time), using
   adjusted daily closes.
2. Rebalance on the last session of each month.
3. For each stock with a full history, compute the return from the close 126
   sessions before the decision date to the close 21 sessions before it (past
   6 months, skipping the most recent month).
4. Rank stocks by this return. Short the top quintile (past winners, the proxy
   for optimistic consensus). Go long the bottom quintile (past losers, the
   proxy for pessimistic consensus).
5. Equal-weight each leg: long leg total +1.0 and short leg total -1.0, so
   gross exposure is 2.0 and the portfolio is dollar-neutral.
6. Hold until the next month-end rebalance, then recompute all weights. Stocks
   without enough history are excluded.

Implementation notes
* The decision date's close is row -1, so the close 126 sessions before it is
  row -127 and the close 21 sessions before it is row -22. lookback = 127.
* "Full history" (as in the extraction notes): a stock is eligible only if it
  has no NaN price anywhere in the 127-row window and positive prices at both
  formation dates.
* If fewer than 50 stocks are eligible, or the window is shorter than 127 rows,
  no positions are held (extraction notes).
* Quintile size is floor(N / 5) stocks per leg (at least 1). Ties in the ranking
  are broken by ticker (stable sort on a ticker-sorted series).
* The engine's forced first decision is not a month-end; the same rule is
  applied there using the latest close.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION = 126     # sessions back to the start of the formation window
SKIP = 21           # sessions skipped at the end of the window
QUINTILE = 0.20
LEG_GROSS = 1.0
MIN_ELIGIBLE = 50


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = FORMATION + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < FORMATION + 1:
            return {}
        window = prices.iloc[-(FORMATION + 1):]
        start = window.iloc[0]
        end = window.iloc[-(SKIP + 1)]
        eligible = window.notna().all() & (start > 0) & (end > 0)
        ret = (end[eligible] / start[eligible] - 1.0)
        ret = ret[np.isfinite(ret.to_numpy(dtype=float))]
        if len(ret) < MIN_ELIGIBLE:
            return {}

        ranked = ret.sort_index().sort_values(kind="stable")
        n = max(1, int(len(ranked) * QUINTILE))
        losers = list(ranked.index[:n])
        winners = list(ranked.index[-n:])

        out: dict[str, float] = {}
        for t in losers:
            out[str(t)] = LEG_GROSS / n
        for t in winners:
            out[str(t)] = -LEG_GROSS / n
        return out
