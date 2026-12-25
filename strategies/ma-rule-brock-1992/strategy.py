"""200-day moving average rule on the Dow (long-short).

Paper: Brock, W., Lakonishok, J. and LeBaron, B. (1992), "Simple Technical
Trading Rules and the Stochastic Properties of Stock Returns", The Journal of
Finance 47(5), 1731-1764. doi:10.1111/j.1540-6261.1992.tb04681.x

Rules (meta.json "rules"):
1. Use daily adjusted closing prices of DIA. Decide at every session's close.
2. Compute the long moving average as the simple mean of the last 200 daily
   closes, including today's. The short average is today's close itself
   (length 1).
3. Buy signal: if today's close is strictly greater than the 200-day average
   times 1.01, set the DIA weight to +1.0 (100% of NAV long).
4. Sell signal: if today's close is strictly less than the 200-day average
   times 0.99, set the DIA weight to -1.0 (100% of NAV short).
5. Otherwise (close within 1% of the average, inclusive), set the weight to 0
   and hold cash. The position depends only on today's close and average, not
   on the previous position.
6. If fewer than 200 closes are available, hold no position.
7. Return the target weight on every session; no holding period, stop-loss or
   volatility scaling applies.

Implementation notes
* Missing values are dropped before the last 200 closes are taken. lookback is
  slightly longer than 200 so that there is a margin for this.
* The target weight is returned on every session, including an explicit 0.0
  inside the band, so the engine rebalances any drift back to the target.
* Orders execute as the engine defines, at the close of the session after the
  signal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "DIA"
SMA_DAYS = 200
UPPER_BAND = 1.01
LOWER_BAND = 0.99


class Strategy(BaseStrategy):
    universe = ["DIA"]
    rebalance = "D"
    lookback = 210

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[TICKER].dropna()
        if len(closes) < SMA_DAYS:
            return {TICKER: 0.0}

        close = float(closes.iloc[-1])
        average = float(closes.iloc[-SMA_DAYS:].mean())

        if close > average * UPPER_BAND:
            return {TICKER: 1.0}
        if close < average * LOWER_BAND:
            return {TICKER: -1.0}
        return {TICKER: 0.0}
