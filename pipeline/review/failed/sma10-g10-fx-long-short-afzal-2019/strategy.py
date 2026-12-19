"""10-month SMA long/short timing on G10 currency pairs.

Paper: Afzal, F., Haiying, P., Afzal, F. and Bhatti, F. G. (2019), "Predicting
Time-Lag Stock Return Using Tactical Asset Allocation Trading Strategies Across
Global Stock Indices", International Journal of Financial Research 11(1),
115-122. doi:10.5430/ijfr.v11n1p115
(The paper times equity indices long/cash. Applying the rule to currencies,
long/short, is this library's extension.)

Rules (meta.json "rules"):
1. Universe: EUR_USD, GBP_USD, AUD_USD, NZD_USD, USD_JPY, USD_CAD, USD_CHF.
2. At each month-end session, take the last available daily close of each of
   the last 10 calendar months (the current month's last close and the 9
   previous month-end closes).
3. Compute the 10-month simple average of those 10 month-end closes.
4. Signal = +1 (long the pair) if the current month-end close is above the
   average, otherwise -1 (short the pair).
5. Each pair gets weight signal/7, so gross exposure is always 1.0 and there
   is no cash.
6. Rebalance monthly. Positions are held until the next month-end. The
   strategy is always invested, long or short in every pair.

Implementation notes
* Month-end closes are the last close of each calendar month in the window.
  Forex sessions are weekdays and prices are ECB reference rates. The window is
  forward-filled so a missing value takes the last available close. The
  decision date's close is the last row, so it is the "current month-end
  close". The engine's one forced initial decision is not a month-end. There
  the latest close stands in for it.
* Month boundaries come from a plain numpy year*12+month key, with no pandas
  groupby or period conversion, so each call is cheap.
* lookback = 260 weekdays (about 12 months) always contains at least 10
  month-ends. No positions are held for a decision (per the extraction notes)
  if any of these holds:
  - fewer than 10 months are in the window;
  - a pair's average is missing;
  - a pair's close is missing.
* Ties (close exactly equal to the average) count as "not above", so the pair
  is shorted.
* The engine earns or pays carry (rollover). The signal uses spot prices only.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_MONTHS = 10
PAIRS = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD", "USD_JPY", "USD_CAD", "USD_CHF"]
WEIGHT = 1.0 / len(PAIRS)


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "GBP_USD", "AUD_USD", "USD_JPY", "USD_CAD", "USD_CHF", "NZD_USD"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) == 0:
            return {}
        idx = pd.DatetimeIndex(prices.index)
        key = np.asarray(idx.year, dtype=np.int64) * 12 + np.asarray(idx.month, dtype=np.int64)
        is_last = np.ones(len(key), dtype=bool)
        is_last[:-1] = key[1:] != key[:-1]
        if int(is_last.sum()) < SMA_MONTHS:
            return {}

        values = prices[PAIRS].ffill().to_numpy(dtype=float)
        month_end = values[is_last][-SMA_MONTHS:]
        sma = month_end.mean(axis=0)
        close = values[-1]
        if not (np.all(np.isfinite(sma)) and np.all(np.isfinite(close))):
            return {}

        return {
            t: (WEIGHT if float(close[i]) > float(sma[i]) else -WEIGHT)
            for i, t in enumerate(PAIRS)
        }
