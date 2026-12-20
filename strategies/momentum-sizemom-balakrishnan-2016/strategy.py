"""Cross-sectional 12-1 momentum long-short on point-in-time S&P 500 members.

Paper: Balakrishnan, A. (2016), "Size, Value, and Momentum Effects in Stock
Returns: Evidence from India", Vision: The Journal of Business Perspective.
doi:10.1177/0972262916628929

Rules (meta.json "rules"):
1. Universe: members of the S&P 500 on each decision date (point-in-time),
   using adjusted daily closes.
2. Decision date: last trading session of each month.
3. Signal: return from the close about 252 sessions ago to the close about 21
   sessions ago (12-month return skipping the latest month). Stocks without
   enough history are excluded.
4. Rank stocks by the signal. Go long the top 20% (equal weight, total +1.0)
   and short the bottom 20% (equal weight, total -1.0).
5. Gross exposure is 2.0 and net exposure is about 0. Hold until the next
   month-end rebalance, when the portfolio is rebuilt.

Implementation notes
* The rules define the signal in sessions, so it is computed from daily rows:
  close 21 sessions before t (row -22) divided by the close 252 sessions
  before t (row -253), minus 1. The extraction step suggested month-end rows;
  the session-based reading follows the rules' wording and is the simplest.
* "Enough history" means both closes exist (not NaN) and are positive. Stocks
  failing this are dropped before ranking.
* The extraction step also suggested holding nothing when fewer than 50 stocks
  are valid. The rules do not say this, so it is not implemented; the only
  guard is that no position is taken if a 20% bucket would hold zero stocks.
* Each bucket holds floor(20% of valid stocks). Ties are broken
  deterministically by ticker (stable sort on the ticker-sorted signal).
* The engine's forced first decision is not a month-end; the same rule is
  applied there.
* lookback = 260 sessions covers the 253 rows the signal needs.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_GAP = 252   # sessions back for the start of the formation period
SKIP = 21        # sessions skipped at the end (latest month)
QUANTILE = 0.20
LEG_TOTAL = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < LONG_GAP + 1:
            return {}
        start = prices.iloc[-1 - LONG_GAP]
        end = prices.iloc[-1 - SKIP]
        valid = start.notna() & end.notna() & (start > 0) & (end > 0)
        signal = (end[valid] / start[valid] - 1.0).sort_index()
        signal = signal[signal.map(math.isfinite)]

        n = int(math.floor(len(signal) * QUANTILE))
        if n == 0:
            return {}

        ranked = signal.sort_values(kind="mergesort")
        losers = list(ranked.index[:n])
        winners = list(ranked.index[-n:])

        w = LEG_TOTAL / n
        out: dict[str, float] = {str(t): float(w) for t in winners}
        for t in losers:
            out[str(t)] = float(-w)
        return out
