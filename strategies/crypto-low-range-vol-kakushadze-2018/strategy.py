"""Calm minus wild coins: low intraday-range volatility in crypto.

Paper: Kakushadze, Z. (2018), "Cryptoasset Factor Models", Algorithmic Finance
7(3-4), 87-104. arXiv:1811.07860. The paper measures the pattern in
cross-sectional regressions; the trading rule is ours.

Rules (meta.json "rules"):
1. The universe is the listed crypto pairs. No type of asset is excluded: the
   stablecoin USDT-USD is ranked like any other coin.
2. At the close of every UTC day t, a coin in the list is eligible if it has a
   high, a low, a close and a volume above zero on each of the 20 days t-19 to t.
3. For each eligible coin, compute U = the average over those 20 days of
   ((high - low) / close) squared, and the volatility signal hlv = 0.5 * ln(U).
4. Rank the eligible coins by hlv. Buy the half with the lowest values and short
   the half with the highest, equally weighted within each side, with +50% of NAV
   in total on the long side and -50% on the short side (our choice). With an odd
   number of coins the middle one is not held. With fewer than 4 eligible coins
   hold nothing (our choice).
5. Recompute the ranking and reset the weights every day, so that each portfolio
   is meant to capture one day of return.

Implementation notes
* The 20-day window includes the decision day t. The squared range ratios are
  averaged first, and 0.5 * ln is taken of that average.
* "Volume above zero" applies to volume. High, low and close must be present, and
  the close must be positive so that the ratio is defined.
* A coin whose hlv is not finite (for example U = 0) is not eligible.
* Ties in hlv are broken by ticker name.
* A full set of target weights is returned every day, so positions are reset to
  target daily. The engine fills each order at the next day's close.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 20
SIDE_WEIGHT = 0.5
MIN_ELIGIBLE = 4


class Strategy(BaseStrategy):
    universe = [
        "BTC-USD", "ETH-USD", "XRP-USD", "LTC-USD", "BCH-USD", "ADA-USD",
        "XLM-USD", "EOS-USD", "TRX-USD", "XMR-USD", "DASH-USD", "ETC-USD",
        "NEO-USD", "ZEC-USD", "DOGE-USD", "BNB-USD", "LINK-USD", "XEM-USD",
        "DCR-USD", "QTUM-USD", "WAVES-USD", "ZRX-USD", "BAT-USD", "USDT-USD",
    ]
    rebalance = "D"
    lookback = WINDOW
    fields = ["high", "low", "volume"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}
        if len(prices) < WINDOW:
            return target

        tickers = sorted(self.universe)
        close = prices[tickers].iloc[-WINDOW:].to_numpy(dtype=float)
        high = ctx.bars["high"][tickers].iloc[-WINDOW:].to_numpy(dtype=float)
        low = ctx.bars["low"][tickers].iloc[-WINDOW:].to_numpy(dtype=float)
        volume = ctx.bars["volume"][tickers].iloc[-WINDOW:].to_numpy(dtype=float)

        complete = (
            np.isfinite(close) & (close > 0.0)
            & np.isfinite(high) & np.isfinite(low)
            & np.isfinite(volume) & (volume > 0.0)
        ).all(axis=0)

        hlv: dict[str, float] = {}
        for i, ticker in enumerate(tickers):
            if not complete[i]:
                continue
            mean_square = float(np.mean(((high[:, i] - low[:, i]) / close[:, i]) ** 2))
            if math.isfinite(mean_square) and mean_square > 0.0:
                hlv[ticker] = 0.5 * math.log(mean_square)

        if len(hlv) < MIN_ELIGIBLE:
            return target

        ranked = sorted(hlv, key=lambda ticker: (hlv[ticker], ticker))
        half = len(ranked) // 2
        for ticker in ranked[:half]:
            target[ticker] = SIDE_WEIGHT / half
        for ticker in ranked[-half:]:
            target[ticker] = -SIDE_WEIGHT / half
        return target
