"""Moving-average timing of dry bulk freight exposure (BDRY).

Paper: Tsioumas, V., Voutsina, K. and Papadimitriou, S. (2025), "Revisiting
rationality in ship investment decisions: empirical evidence from the dry bulk
market", Maritime Business Review. doi:10.1108/mabr-01-2025-0012

Rules (meta.json "rules"):
1. Use only BDRY, month-end closing prices.
2. At each month-end compute the simple average of the last 10 month-end
   closes, including the current one.
3. If the current close is above that average, hold a 100% long weight in
   BDRY; otherwise hold 0% (cash).
4. No shorting and no leverage. Expected to be out of the market roughly
   40-55% of the time.

Implementation notes
* Month-end closes are the last close of each calendar month in the window.
  The decision date's close is the last row, so it is the "current month-end
  close". (The engine's one forced initial decision is not a month-end; there
  the latest close stands in for it.)
* lookback = 260 sessions (about 12 months) normally holds at least 10
  month-ends. If fewer than 10 month-end closes are available (or a price is
  missing), the strategy holds cash, as the extraction notes ask.
* "Above" is strict: a close equal to the average means cash.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BDRY"
SMA_MONTHS = 10
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        series = prices[TICKER].dropna()
        if series.empty:
            return {TICKER: 0.0}
        month_end = series.groupby(series.index.to_period("M")).last()
        if len(month_end) < SMA_MONTHS:
            return {TICKER: 0.0}
        sma = float(month_end.iloc[-SMA_MONTHS:].mean())
        close = float(series.iloc[-1])
        if not (math.isfinite(sma) and math.isfinite(close)):
            return {TICKER: 0.0}
        return {TICKER: LONG_WEIGHT if close > sma else 0.0}
