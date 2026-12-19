"""50-day moving average rule on Bitcoin and Ether.

Paper: Marshall, B. R., Nguyen, N. H. and Visaltanachoti, N. (2016), "Time
series momentum and moving average trading rules", Quantitative Finance.
doi:10.1080/14697688.2016.1205209
(The paper does not test crypto; this applies its MA rule to BTC and ETH.)

Rules (meta.json "rules"):
1. Each UTC day, compute the 50-day simple moving average of daily closes for
   BTC-USD and ETH-USD, including the current day's close.
2. Each coin has a target slice of 50% of NAV.
3. If a coin's close is above its 50-day average, hold its 50% slice long;
   otherwise hold nothing in it (cash).
4. Rebalance daily. Trades execute at the next session's close, as in the
   engine. No shorting and no leverage.
5. A coin without 50 days of history is not held. The strategy is out of the
   market for part of the time, roughly 40-50% per coin.

Implementation notes
* The condition is strict: close > SMA50. A tie means no position.
* "Rebalance daily" is read literally: every day the target weights (0.5 or 0
  per coin) are returned, so a held slice that has drifted is reset to 50%.
* The SMA uses the last 50 daily closes (current day included). A coin with
  fewer than 50 valid closes in the window, or a NaN close, gets weight 0. If
  only one coin qualifies it still gets 0.5 or 0; weights are never rescaled.
* Crypto runs on the 24/7 calendar, so 50 days are 50 calendar days.
* lookback = 60 days, enough for the 50 closes.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_DAYS = 50
SLICE = 0.50


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD"]
    rebalance = "D"
    lookback = 60

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            if t not in prices.columns:
                out[t] = 0.0
                continue
            window = prices[t].iloc[-SMA_DAYS:]
            if len(window) < SMA_DAYS or window.isna().any():
                out[t] = 0.0
                continue
            close = float(window.iloc[-1])
            sma = float(window.mean())
            if math.isfinite(close) and math.isfinite(sma) and close > sma:
                out[t] = SLICE
            else:
                out[t] = 0.0
        return out
