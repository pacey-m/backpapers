"""Cross-sectional momentum long-short on S&P 500 stocks (momentum decay test).

Paper: Hwang, S. and Rubesam, A. (2013), "The disappearance of momentum",
European Journal of Finance. doi:10.1080/1351847x.2013.865654

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date (point-in-time).
2. At each month-end, compute each stock's return from the close 252 sessions
   earlier to the close 21 sessions earlier (12-1 momentum, skipping the latest
   month). Drop stocks lacking this history.
3. Rank stocks by this return. Long the top decile, short the bottom decile.
4. Weights: equal within each leg, +0.5 total long and -0.5 total short
   (gross 1.0, dollar neutral).
5. Hold until the next month-end rebalance, then recompute.

Implementation notes
* Positional lookback: with the decision date t as the last row, the close 21
  sessions earlier is prices.iloc[-22] and the close 252 sessions earlier is
  prices.iloc[-253]; momentum = P(t-21) / P(t-252) - 1. A stock lacks the
  history if either close is missing or not positive.
* Names per leg = floor(n / 10), at least 1, where n is the number of stocks
  with valid momentum. If fewer than 20 stocks are valid (or the window is too
  short), the portfolio is flat.
* Ties are broken deterministically by ticker (stable sort on ticker-sorted data).
* lookback = 260 sessions covers the 253 rows needed.
* The engine's forced first decision is not a month-end; the same rule is
  applied there using the latest close as t.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP = 21
FORMATION = 252
MIN_STOCKS = 20
DECILE = 10
LEG_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < FORMATION + 1:
            return {}
        recent = prices.iloc[-(SKIP + 1)]
        past = prices.iloc[-(FORMATION + 1)]
        valid = recent.notna() & past.notna() & (recent > 0) & (past > 0)
        mom = (recent[valid] / past[valid] - 1.0).sort_index()
        n = len(mom)
        if n < MIN_STOCKS:
            return {}
        k = max(n // DECILE, 1)
        ranked = mom.sort_values(ascending=False, kind="mergesort")
        longs = list(ranked.index[:k])
        shorts = list(ranked.sort_values(ascending=True, kind="mergesort").index[:k])
        w: dict[str, float] = {}
        for t in longs:
            w[str(t)] = LEG_GROSS / k
        for t in shorts:
            w[str(t)] = -LEG_GROSS / k
        return w
