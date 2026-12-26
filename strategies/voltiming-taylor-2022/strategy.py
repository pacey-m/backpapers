"""Volatility timing of the stock market, hedged against static exposure.

Paper: Taylor, N. J. (2022), "The Determinants of Volatility Timing
Performance", Journal of Financial Econometrics. doi:10.1093/jjfinec/nbac002

Rules (meta.json "rules"):
1. Trade one instrument, ES=F. Decide on the last session of each month.
2. Compute daily simple returns of ES=F from closing prices up to and including
   the decision date.
3. Forecast variance: the mean of the squared daily returns over the last 21
   sessions (not demeaned).
4. Reference variance: the mean of the squared daily returns over the last 504
   sessions, including the latest 21.
5. Timed exposure = reference variance divided by forecast variance, capped at
   2.0 to temper leverage (it is never negative).
6. Target weight in ES=F = timed exposure minus 1.0 (the static position). The
   weight therefore lies between -1.0 and +1.0: long after calm months, short
   after months more volatile than the two-year norm.
7. If fewer than 504 daily returns are available, or the forecast variance is
   zero, hold a weight of zero.
8. Hold the weight until the next month-end. There is no other position.

Implementation notes
* Missing prices are dropped before computing returns.
* lookback = 505 closing prices, which give the 504 daily returns.
* The target weight is returned at every decision, so the position is brought
  back to target each month-end.
* The engine's one forced initial decision, before reporting starts, need not be
  a month-end. The same calculation is applied there, using data up to that date.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "ES=F"
FORECAST_WINDOW = 21
REFERENCE_WINDOW = 504
MAX_EXPOSURE = 2.0
STATIC_EXPOSURE = 1.0


class Strategy(BaseStrategy):
    universe = ["ES=F"]
    rebalance = "M"
    lookback = REFERENCE_WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].dropna()
        returns = close.pct_change().iloc[1:]
        if len(returns) < REFERENCE_WINDOW:
            return {TICKER: 0.0}

        squared = returns ** 2
        forecast_var = float(squared.iloc[-FORECAST_WINDOW:].mean())
        reference_var = float(squared.iloc[-REFERENCE_WINDOW:].mean())
        if forecast_var <= 0.0:
            return {TICKER: 0.0}

        exposure = min(reference_var / forecast_var, MAX_EXPOSURE)
        return {TICKER: float(exposure - STATIC_EXPOSURE)}
