"""10-day moving-average timing of equity index futures.

Paper: Lutey, M. (2022), "Robust Testing for Bollinger Band, Moving Average and
Relative Strength Index", Journal of Finance Issues 20(1).
doi:10.58886/jfi.v20i1.3218

Rules (meta.json "rules"):
1. Trade four equity index futures (ES=F, NQ=F, RTY=F, YM=F). Each market has
   its own fixed slice of 25% of NAV in notional exposure (our choice), and its
   signal uses only its own prices.
2. At every session's close, compute for each market the simple moving average
   of the last 10 daily closes: the current close and the 9 before it.
3. If a market's current close is strictly above its 10-day average, set its
   target weight to +0.25. Otherwise (at or below the average) set it to 0.
   Never go short. Each market is expected to be out roughly 40% of the time
   (our estimate).
4. Recompute the signal every session and hold the resulting position for the
   following trading day, switching in or out whenever the close moves across
   the average.

Implementation notes
* Closes are the back-adjusted front-contract settlement prices. The average
  uses the last 10 non-missing closes of each market, including the latest.
* A market with fewer than 10 closes gets weight 0. Its slice is not given to
  the other markets.
* The full target weights of all four markets are returned on every session, so
  a held position is brought back to 25% of NAV each day.
* The engine executes each decision at the next session's close.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_DAYS = 10
SLICE = 0.25


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "RTY=F", "YM=F"]
    rebalance = "D"
    lookback = 20

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        targets: dict[str, float] = {}
        for ticker in self.universe:
            closes = prices[ticker].dropna().iloc[-SMA_DAYS:]
            above = len(closes) == SMA_DAYS and closes.iloc[-1] > closes.mean()
            targets[ticker] = SLICE if above else 0.0
        return targets
