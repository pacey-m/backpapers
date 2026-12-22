"""10-month trend filter on Treasury and commodity futures.

Paper: Clare, A., Seaton, J., Smith, P. N. and Thomas, S. (2017), "Reducing
Sequence Risk Using Trend Following and the CAPE Ratio", Financial Analysts
Journal 73(4), 91-103. doi:10.2469/faj.v73.n4.5

Rules (meta.json "rules"):
1. Universe: ZN=F, ZB=F, CL=F, GC=F, HG=F (front-month, back-adjusted futures).
   Each has a fixed slice of 20% of NAV.
2. At each month-end session, take the closing price of each future on the last
   session of each of the last 10 months (the current month-end and the nine
   before it), and compute their simple average (the 10-month moving average).
   Since prices are back-adjusted, use only this ratio of the current price to
   the average.
3. If the current month-end close is above its 10-month average, set that
   future's weight to +0.20; otherwise set it to 0. No shorts.
4. Capital in slices that are off is held in cash (no interest). Gross exposure
   is at most 1.0.
5. Trades execute at the next session's close. Expect each slice to be out of
   the market roughly 35-45% of the time.

Implementation notes
* Month-end closes are the last close of each calendar month in the window; the
  decision date's close is the last row, so it is the "current month-end close".
  (The engine's forced initial decision is not a month-end; there the latest
  close stands in for it.)
* "Close above its average" is tested as close > average. This is the same as
  ratio > 1 whenever the average is positive, and stays correct if a
  back-adjusted series ever has a non-positive level (where a ratio would flip
  sign). No logs are used.
* A future with fewer than 10 month-end observations, or a NaN close/average,
  gets weight 0 (cash).
* lookback = 260 sessions (about 12 months) always contains at least 10
  month-ends.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_MONTHS = 10
SLICE = 0.20


class Strategy(BaseStrategy):
    universe = ["ZN=F", "ZB=F", "CL=F", "GC=F", "HG=F"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        out: dict[str, float] = {}
        for t in self.universe:
            if t not in prices.columns:
                out[t] = 0.0
                continue
            series = month_end[t].dropna()
            if len(series) < SMA_MONTHS:
                out[t] = 0.0
                continue
            sma = float(series.iloc[-SMA_MONTHS:].mean())
            close = float(prices[t].iloc[-1])
            if math.isfinite(close) and math.isfinite(sma) and close > sma:
                out[t] = SLICE
            else:
                out[t] = 0.0
        return out
