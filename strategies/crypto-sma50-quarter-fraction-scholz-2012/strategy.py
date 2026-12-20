"""Crypto 50-day SMA long/short with a small fixed fraction.

Paper: Scholz, P. (2012), "Size matters! How position sizing determines risk
and return of technical timing strategies", working paper (EconStor).
https://www.econstor.eu/bitstream/10419/55526/1/685609758.pdf

Rules (meta.json "rules"):
1. Universe: BTC-USD and ETH-USD, on the 24/7 crypto calendar, decided every
   day (D).
2. On each day, compute each coin's 50-day simple moving average of daily
   closes, including today's close.
3. If today's close is above the SMA, the target weight for that coin is +0.25
   of NAV (long). If it is at or below the SMA, the target is -0.25 (short).
4. The fraction is fixed at 0.25 of current NAV per coin and is recomputed from
   NAV every day, so it is a relative position. Total gross exposure is
   therefore always 0.5, and the remaining 0.5 stays in cash.
5. If a coin has fewer than 50 closes available, its weight is 0.

Implementation notes
* The full target weights are returned every day (never "no change"), so each
  coin is reset to +/-0.25 of current NAV daily, as rule 4 requires.
* The SMA is the mean of the last 50 non-missing closes, today's included. A
  coin with fewer than 50 closes, or a missing/non-positive close today, gets
  weight 0.
* lookback = 50 days: exactly the rows the SMA needs. ETH-USD data starts on
  2017-11-09, so this keeps the late start as short as possible.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_DAYS = 50
FRACTION = 0.25


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD"]
    rebalance = "D"
    lookback = 50

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            if t not in prices.columns:
                out[t] = 0.0
                continue
            closes = prices[t].dropna()
            if len(closes) < SMA_DAYS:
                out[t] = 0.0
                continue
            close = float(prices[t].iloc[-1])
            sma = float(closes.iloc[-SMA_DAYS:].mean())
            if not (math.isfinite(close) and math.isfinite(sma)) or close <= 0.0:
                out[t] = 0.0
                continue
            out[t] = FRACTION if close > sma else -FRACTION
        return out
