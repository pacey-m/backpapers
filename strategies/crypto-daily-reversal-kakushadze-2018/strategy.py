"""One-day cross-sectional reversal in cryptocurrencies.

Paper: Kakushadze, Z. (2018), "Cryptoasset Factor Models", Algorithmic Finance
7(3-4), 87-104. arXiv:1811.07860. The paper measures the reversal pattern in
regressions; the trading rule built on it is ours.

Rules (meta.json "rules"):
1. Trade BTC-USD, ETH-USD and LTC-USD (our choice of coins) on daily bars of UTC
   calendar days. Decide once a day at the close (24:00 UTC); orders fill at the
   start of the next UTC day.
2. For each coin, compute the signal as the natural log of the close divided by
   the open of the UTC day that has just ended. No other days enter the signal.
3. Compare each coin's signal with the equal-weighted average signal of the
   coins available that day (our choice of split). Coins below the average are
   bought and coins above it are shorted, because the paper finds next-day
   returns are negatively related to this signal.
4. Give the long side a total weight of +50% of NAV and the short side -50%,
   split equally among the coins on each side (our choice). A coin exactly at
   the average gets zero. If fewer than two coins have a valid bar, or either
   side is empty, hold only cash.
5. Hold the positions for one day. At each daily decision, reset the weights
   from the newest signal, with no stop, filter or volatility scaling.

Implementation notes
* One daily bar per coin (bar "1Day", lookback 1): the last row is the UTC day
  that has just ended at the "close" decision.
* A coin whose open or close is missing or not positive is left out of that
  day's signal and average, and gets zero weight.
* Signals within TOLERANCE of the average count as equal to it.
* Full target weights are returned at every decision (never "no change"), so the
  positions are reset daily.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SIDE_WEIGHT = 0.50
MIN_COINS = 2
TOLERANCE = 1e-12


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "LTC-USD"]
    rebalance = "I"
    decision_times = ["close"]
    bar = "1Day"
    fields = ["open", "close"]
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}
        if len(prices) == 0:
            return target

        opens = prices["open"].iloc[-1]
        closes = prices["close"].iloc[-1]

        signals: dict[str, float] = {}
        for ticker in self.universe:
            day_open = float(opens[ticker])
            day_close = float(closes[ticker])
            if math.isfinite(day_open) and math.isfinite(day_close) and day_open > 0.0 and day_close > 0.0:
                signals[ticker] = math.log(day_close / day_open)

        if len(signals) < MIN_COINS:
            return target

        average = sum(signals.values()) / len(signals)
        longs = [t for t, s in signals.items() if s < average - TOLERANCE]
        shorts = [t for t, s in signals.items() if s > average + TOLERANCE]
        if not longs or not shorts:
            return target

        for ticker in longs:
            target[ticker] = SIDE_WEIGHT / len(longs)
        for ticker in shorts:
            target[ticker] = -SIDE_WEIGHT / len(shorts)
        return target
