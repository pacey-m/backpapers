"""Two-state volatility regime timing on major cryptocurrencies.

Paper: Bejaoui, A., Ben Sassi, S. and Majdoub, J. (2019), "Market dynamics,
cyclical patterns and market states", Studies in Economics and Finance.
doi:10.1108/sef-08-2019-0302

Rules (meta.json "rules"):
1. Universe: BTC-USD, LTC-USD, ETH-USD, XRP-USD. Each coin has a fixed 25%
   slice of NAV.
2. Each day (UTC close), compute for each coin the daily simple returns and
   vol20, the standard deviation of the last 20 daily returns.
3. Compute the regime threshold as the median of the coin's vol20 values over
   the last 120 days (including today).
4. State is 'calm' if today's vol20 is at or below the threshold, otherwise
   'turbulent'.
5. Target weight is 0.25 for a coin in the calm state, and 0 in the turbulent
   state. There are no shorts and the rest is cash.
6. Skip a coin (weight 0) until it has at least 140 days of history.
7. The strategy is expected to be out of each coin about half of the time.

Implementation notes
* Crypto calendar: one row per UTC day, weekends included.
* vol20 is the sample standard deviation (ddof=1) of the last 20 daily simple
  returns. 120 vol20 values need 20 + 119 returns, i.e. 140 closes, which is
  also the "140 days of history" minimum, so lookback = 140.
* "History" is counted as the number of non-missing closes of the coin in the
  window; a coin with fewer than 140, or with a missing vol20/threshold, gets 0.
* The target weights are returned every day, so a held coin is brought back to
  exactly 25% of NAV each day (the simplest reading of "target weight").
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.25
VOL_WINDOW = 20
MEDIAN_WINDOW = 120
MIN_HISTORY = 140


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "LTC-USD", "ETH-USD", "XRP-USD"]
    rebalance = "D"
    lookback = MIN_HISTORY

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            out[t] = 0.0
            if t not in prices.columns:
                continue
            close = prices[t].dropna()
            if len(close) < MIN_HISTORY:
                continue
            rets = close.pct_change()
            vol20 = rets.rolling(VOL_WINDOW).std()
            recent = vol20.iloc[-MEDIAN_WINDOW:]
            if recent.isna().any():
                continue
            threshold = float(recent.median())
            today = float(recent.iloc[-1])
            if not (math.isfinite(threshold) and math.isfinite(today)):
                continue
            if today <= threshold:
                out[t] = SLICE
        return out
