"""10-month moving-average trend filter on US equities (sequence risk engine).

Paper: Clare, A., Seaton, J., Smith, P. N. and Thomas, S. (2017), "Reducing
Sequence Risk Using Trend Following and the CAPE Ratio", Financial Analysts
Journal 73(4), 91-103. doi:10.2469/faj.v73.n4.5

Rules (meta.json "rules"):
1. At each month-end session, take the month-end closes of SPY for the last
   10 months, including the current one, and compute their simple average.
2. If the current month-end close is above that 10-month average, set the SPY
   weight to 1.0 for the next month.
3. Otherwise set the SPY weight to 0 and hold cash, which earns nothing.
4. No leverage and no shorting. The strategy is expected to be out of the
   market roughly one third of the time.
5. Do not trade before 10 month-end observations are available.

Implementation notes
* Month-end closes are the last close of each calendar month in the window.
  The decision date's close is the last row, so it is the "current month-end
  close". (The engine's one forced initial decision, two sessions before
  OOS_START, is not a month-end; there the latest close stands in for it.)
* lookback = 260 sessions (about 12 months) always holds at least 10 monthly
  observations. If fewer than 10 are present, the strategy returns None
  ("no change"), which keeps the portfolio flat before the first trade (rule 5).
* A close exactly equal to the average counts as "not above" and goes to cash.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_MONTHS = 10
TICKER = "SPY"


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[TICKER].dropna()
        month_end = closes.groupby(closes.index.to_period("M")).last()
        if len(month_end) < SMA_MONTHS:
            return None
        sma = float(month_end.iloc[-SMA_MONTHS:].mean())
        close = float(closes.iloc[-1])
        return {TICKER: 1.0 if close > sma else 0.0}
