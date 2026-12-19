"""Retail-style crypto momentum (time-series, large coins).

Paper: Kogan, S., Makarov, I., Niessner, M. and Schoar, A. (2024), "Are cryptos
different? Evidence from retail trading", Journal of Financial Economics.
doi:10.1016/j.jfineco.2024.103897

Rules (meta.json "rules"):
1. Universe: BTC-USD, ETH-USD, XRP-USD, LTC-USD, BCH-USD. Decide every UTC day
   at the close.
2. For each coin compute the return over the last 7 daily sessions (close today
   / close 7 sessions ago - 1).
3. If the return is above 0, the coin's signal is +1; if below 0, the signal
   is -1.
4. Each coin gets weight signal / 5 (so gross exposure is at most 1, 20% per
   coin).
5. Coins without 7 sessions of history get weight 0. Target weights are
   recomputed daily.

Implementation notes
* Crypto runs on the 24/7 calendar, so a "session" is a UTC calendar day and
  "7 sessions ago" is the row 7 days before the decision date (iloc[-8]).
* A return of exactly 0 (signal 0) gives weight 0, as does a missing, NaN or
  non-positive price.
* Weights are re-sent every day as the rules say (no "keep" values), so drift
  back to 20% per coin is traded daily and pays costs.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

HORIZON = 7
N_COINS = 5


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "XRP-USD", "LTC-USD", "BCH-USD"]
    rebalance = "D"
    lookback = HORIZON + 3

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            w = 0.0
            if t in prices.columns and len(prices) >= HORIZON + 1:
                now = float(prices[t].iloc[-1])
                past = float(prices[t].iloc[-(HORIZON + 1)])
                if math.isfinite(now) and math.isfinite(past) and past > 0.0 and now > 0.0:
                    ret = now / past - 1.0
                    if ret > 0.0:
                        w = 1.0 / N_COINS
                    elif ret < 0.0:
                        w = -1.0 / N_COINS
            out[t] = w
        return out
