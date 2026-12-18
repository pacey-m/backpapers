"""10-month moving average trend rule on G10 currency pairs.

Paper: Zakamulin, V. and Giner, J. (2020), "Trend following with momentum
versus moving averages: a tale of differences", Quantitative Finance.
doi:10.1080/14697688.2020.1716057

Rules (meta.json "rules"):
1. Universe: EUR_USD, GBP_USD, AUD_USD, USD_JPY, USD_CAD, USD_CHF. Decisions
   are made at each month-end (last weekday session of the month).
2. For each pair, take the month-end closing price of the current month and of
   the nine previous months (10 month-end prices) and compute their simple
   average.
3. Signal is +1 (long the pair) if the current month-end price is above that
   average, and -1 (short the pair) if it is at or below it.
4. Each pair gets weight signal/6, so gross exposure is 1.0 and the weights
   always sum to at most 1 in absolute value.
5. Hold the weights until the next month-end. There are no stops and no cash
   buffer. The strategy is always invested in all six pairs, long or short.

Implementation notes
* The month-end price is the last daily price of each calendar month in the
  window. The decision date's close is the last row, so it is the "current
  month-end price". (The engine's one forced initial decision is not a
  month-end; there the latest close stands in for it.)
* lookback = 260 weekdays (about 12 months) always contains at least 10
  month-ends. If fewer than 10 month-end prices exist, or any of them is
  missing, the decision is skipped (return None, no trade).
* A tie (price equal to the average) counts as short.
* Forex weights are notional exposure; the engine adds the rollover (carry) to
  the spot returns. The signal uses spot prices only, as the rules say.
* Month-ends are found with plain numpy on the index (no groupby) to keep each
  call fast.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_MONTHS = 10
PAIRS = ["EUR_USD", "GBP_USD", "AUD_USD", "USD_JPY", "USD_CAD", "USD_CHF"]
WEIGHT = 1.0 / len(PAIRS)


class Strategy(BaseStrategy):
    universe = list(PAIRS)
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) == 0 or any(t not in prices.columns for t in PAIRS):
            return None
        values = prices[PAIRS].to_numpy(dtype=float)
        idx = pd.DatetimeIndex(prices.index)
        key = np.asarray(idx.year, dtype=np.int64) * 12 + np.asarray(idx.month, dtype=np.int64)
        is_last = np.append(key[1:] != key[:-1], True)
        month_end = values[is_last][-SMA_MONTHS:]
        if month_end.shape[0] < SMA_MONTHS or not np.isfinite(month_end).all():
            return None
        sma = month_end.mean(axis=0)
        current = month_end[-1]
        return {
            t: (WEIGHT if current[i] > sma[i] else -WEIGHT)
            for i, t in enumerate(PAIRS)
        }
