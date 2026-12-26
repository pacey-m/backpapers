"""Long-short 10-month moving average on G10 currency pairs.

Paper: Afzal, F., Haiying, P., Afzal, F. and Bhatti, F. G. (2020), "Predicting
Time-Lag Stock Return Using Tactical Asset Allocation Trading Strategies Across
Global Stock Indices", International Journal of Financial Research 11(1),
115-122. doi:10.5430/ijfr.v11n1p115

Rules (meta.json "rules"):
1. Universe: the seven currency pairs EUR_USD, GBP_USD, AUD_USD, NZD_USD,
   USD_JPY, USD_CHF and USD_CAD.
2. Decide on the last session of each month. For each pair, take the month-end
   closing rate (the last available daily close of each calendar month, with the
   decision date as the current month-end).
3. Compute the 10-month simple moving average: the mean of the current month-end
   close and the nine month-end closes before it.
4. If the pair's current month-end close is strictly above its average, set its
   weight to +1/7 (long the base currency against the quote currency). If it is
   strictly below, set its weight to -1/7 (short the pair). If it equals the
   average, set 0.
5. The signal uses the exchange rate as quoted, without any interest-rate
   difference. For USD_JPY, USD_CHF and USD_CAD, a long position is long the US
   dollar.
6. A pair with fewer than 10 month-end closes gets weight 0; the other weights
   stay at 1/7 and are not scaled up.
7. Gross exposure is therefore at most 100% of NAV. Positions are held until the
   next month-end decision, and the portfolio is normally always in the market.

Implementation notes
* Month-end closes are the last non-missing close of each calendar month in the
  window, taken pair by pair. The latest one is the "current month-end close".
* The engine's one forced initial decision is usually not a month-end; there the
  latest close stands in for the current month-end close.
* lookback = 260 weekdays (about 12 months) always contains at least 10
  month-ends.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_MONTHS = 10
SLICE = 1.0 / 7.0


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD",
        "GBP_USD",
        "AUD_USD",
        "NZD_USD",
        "USD_JPY",
        "USD_CHF",
        "USD_CAD",
    ]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        target: dict[str, float] = {}
        for pair in self.universe:
            closes = month_end[pair].dropna()
            if len(closes) < SMA_MONTHS:
                target[pair] = 0.0
                continue
            current = float(closes.iloc[-1])
            average = float(closes.iloc[-SMA_MONTHS:].mean())
            if current > average:
                target[pair] = SLICE
            elif current < average:
                target[pair] = -SLICE
            else:
                target[pair] = 0.0
        return target
