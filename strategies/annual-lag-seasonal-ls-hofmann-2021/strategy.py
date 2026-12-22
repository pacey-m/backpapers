"""Annual-lag seasonality long-short in S&P 500 stocks.

Paper: Hofmann, D. and Keiber, K. L. (2021), "Seasonalities in the German
stock market", Financial Markets and Portfolio Management 35, 151-192.
doi:10.1007/s11408-020-00373-1

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date (point in time), using
   adjusted daily closes.
2. Decision on the last session of each month (T); trades execute at the next
   session's close per the engine.
3. Month-end close series: take each stock's close on the last session of each
   calendar month.
4. Signal: for each stock, the simple return of the calendar month that ended
   11 month-ends before T, that is P(T-11 month-ends)/P(T-12 month-ends) - 1.
   This is the month exactly 12 months before the month being predicted (lag 12).
5. Drop stocks with missing prices for either of those two month-ends.
6. Rank stocks by this signal into deciles. Go long the top decile with equal
   weights summing to +1.0, and short the bottom decile with equal weights
   summing to -1.0 (gross exposure 2).
7. Hold until the next month-end, then recompute everything; the book is fully
   re-formed each month.
8. If fewer than 50 stocks have a valid signal, hold no positions.

Implementation notes
* Month-end closes are the rows of the last session of each calendar month in
  the window, so T (the decision date, the last row) is the latest "month-end".
  The engine's forced first decision is not a month-end; there the latest close
  stands in for T, as with any decision.
* Decile size = floor(n / 10) for n valid stocks (at least 5 since n >= 50).
  Ties are broken deterministically by ticker.
* A signal that is not finite (missing or zero price) counts as missing.
* lookback = 300 sessions always covers the 13 month-ends needed.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LAG_END = 11      # month-end at which the lagged month ends (T-11)
LAG_START = 12    # month-end at which the lagged month starts (T-12)
MIN_STOCKS = 50
N_BUCKETS = 10
LEG_GROSS = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        months = prices.index.to_period("M")
        last_dates = pd.Series(prices.index, index=prices.index).groupby(months).max()
        month_end = prices.loc[pd.DatetimeIndex(last_dates.to_numpy())]
        if len(month_end) < LAG_START + 1:
            return {}

        p_end = month_end.iloc[-(LAG_END + 1)]
        p_start = month_end.iloc[-(LAG_START + 1)]
        signal = p_end / p_start - 1.0
        signal = signal.replace([np.inf, -np.inf], np.nan).dropna()
        if len(signal) < MIN_STOCKS:
            return {}

        ranked = sorted(
            ((float(v), str(t)) for t, v in signal.items() if math.isfinite(float(v))),
        )
        n = len(ranked)
        if n < MIN_STOCKS:
            return {}
        k = n // N_BUCKETS
        shorts = [t for _, t in ranked[:k]]
        longs = [t for _, t in ranked[-k:]]

        w: dict[str, float] = {}
        for t in longs:
            w[t] = LEG_GROSS / k
        for t in shorts:
            w[t] = -LEG_GROSS / k
        return w
