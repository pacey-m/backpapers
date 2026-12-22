"""10-month moving-average trend filter on G10 currency pairs (long/short).

Paper: Clare, A., Seaton, J., Smith, P. N. and Thomas, S. (2017), "Reducing
Sequence Risk Using Trend Following and the CAPE Ratio", Financial Analysts
Journal 73(4), 91-103. doi:10.2469/faj.v73.n4.5

Rules (meta.json "rules"):
1. Universe: EUR_USD, GBP_USD, AUD_USD, USD_JPY, USD_CHF. Each pair gets a
   slice of 20% of NAV.
2. At each month-end (the last weekday session of the month), take the pair's
   closing rate on that session and on each of the 9 previous month-ends.
   These are the last session of each of the preceding months.
3. Compute the simple average of those 10 month-end rates (the current one
   plus the nine before it).
4. If the current month-end rate is above the 10-month average, set the pair's
   weight to +0.20 (long the base currency against the quote). If it is below
   or equal, set the weight to -0.20.
5. Total gross exposure is therefore 1.0 and there is no cash slice. Hold
   until the next month-end, then recompute all signals.
6. No decision is made until 10 month-end rates are available. Hold zero
   weights until then.

Implementation notes
* Forex calendar: one session per weekday, so lookback counts weekdays.
  lookback = 260 weekdays (about 12 months) always contains at least 10
  calendar months; the earliest month in the window may start part-way but
  its last row is still that month's true last session.
* Month-end rates are the last close of each calendar month in the window.
  The decision date's close is the last row, so it is the "current month-end
  rate". (The engine's one forced initial decision is usually not a
  month-end; there the latest close stands in for it.)
* If fewer than 10 month-end rates are available (or a rate is missing) for
  a pair, that pair gets weight 0 (rule 6).
* Carry/rollover is earned or paid by the engine; the signal uses spot rates
  only, as the rules specify.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_MONTHS = 10
SLICE = 0.20


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "GBP_USD", "AUD_USD", "USD_JPY", "USD_CHF"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        out: dict[str, float] = {}
        for t in self.universe:
            series = month_end[t].dropna()
            if len(series) < SMA_MONTHS:
                out[t] = 0.0
                continue
            window = series.iloc[-SMA_MONTHS:]
            current = float(window.iloc[-1])
            sma = float(window.mean())
            if not (math.isfinite(current) and math.isfinite(sma)):
                out[t] = 0.0
                continue
            out[t] = SLICE if current > sma else -SLICE
        return out
