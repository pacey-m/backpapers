"""Carbon allowance mean reversion to a 12-month average.

Paper: Okeyo, J. O., Ngare, P. O., Weke, P. G. O. and Mwau, C. M. (2026),
"A Diagnostic Evaluation of Seasonal Ornstein-Uhlenbeck Jump Models for Carbon
Prices: In-Sample Fit vs. Out-of-Sample Performance", Econometrics 14(4), 56.
doi:10.3390/econometrics14040056

Rules (meta.json "rules"):
1. Use month-end adjusted closes of KRBN.
2. At each month-end, compute MA = the simple average of the last 12 month-end
   closes, including the current one.
3. Compute the deviation d = ln(close) - ln(MA).
4. If d < 0 (price below its mean), set the KRBN weight to +1.0. If d > 0, set
   the weight to -1.0. If d is exactly 0, hold cash.
5. No signal is generated until 12 month-ends of history exist.
6. The position is expected to be long about half the time and short the rest;
   it is never flat except in the exact-zero case.
7. Rebalance monthly; trades execute at the next session's close.

Implementation notes
* Month-end closes are the last close of each calendar month in the window. The
  decision date's close is the last row, so it is the "current month-end close".
  The engine's one forced initial decision is not a month-end; there the latest
  close stands in for the current month-end close.
* lookback = 280 sessions (about 13 months) holds at least 12 month-ends. If
  fewer than 12 month-end closes are available, the weight is 0 (no signal).
* Missing or non-positive prices give no signal (weight 0).
* The rules set the weight to +1 / -1 at every month-end, so the position is
  re-sent (rebalanced back to exactly +1 or -1) each month.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "KRBN"
MA_MONTHS = 12
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "M"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        series = prices[TICKER].dropna()
        if series.empty:
            return {TICKER: 0.0}
        month_end = series.groupby(series.index.to_period("M")).last()
        if len(month_end) < MA_MONTHS:
            return {TICKER: 0.0}
        ma = float(month_end.iloc[-MA_MONTHS:].mean())
        close = float(month_end.iloc[-1])
        if not (close > 0.0 and ma > 0.0) or not (math.isfinite(close) and math.isfinite(ma)):
            return {TICKER: 0.0}
        d = math.log(close) - math.log(ma)
        if d < 0.0:
            return {TICKER: WEIGHT}
        if d > 0.0:
            return {TICKER: -WEIGHT}
        return {TICKER: 0.0}
