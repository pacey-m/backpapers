"""Cross-sectional return seasonality at monthly rebalancing lags (weekly long-short).

Paper: Bogousslavsky, V. (2016), "Infrequent Rebalancing, Return
Autocorrelation, and Seasonality", The Journal of Finance. doi:10.1111/jofi.12436

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date. Decisions are made on the
   last session of each week.
2. Build weekly returns from the closes on the last session of each week, for
   each stock with complete history.
3. For each stock, compute the signal as the simple average of its weekly
   returns at lags 4, 8, 12, 16 and 20 weeks. Lag k means the weekly return
   that ended k weeks before the current decision date. Lag 0 is the week just
   ended.
4. Rank stocks by the signal. Go long the top 10% (decile) at equal weight,
   total +1.0. Go short the bottom 10% at equal weight, total -1.0. Gross
   exposure is 2.0.
5. Stocks with missing data for any of the five lags are excluded. Rebalance
   fully each week.

Implementation notes
* Week-end closes are the closes on the last session of each calendar week in
  the window (taken as the actual row, so a missing close stays NaN rather than
  being replaced by an earlier one). The decision date is the last row, so it
  is the current week-end. (The engine's forced first decision is not a
  week-end; there the latest close stands in for it.)
* Weekly return at position i = close_i / close_{i-1} - 1. Lag 0 is the last
  weekly return, so lag k is the return k rows before it; lag 20 needs 22
  week-end closes. lookback = 140 sessions (about 28 weeks) covers that.
* A stock is excluded if any of the five lagged returns is NaN or not finite.
* Decile size = max(1, floor(0.1 * number of eligible stocks)). Ties in the
  signal are broken by ticker name. With fewer than 2 eligible stocks the
  portfolio is flat.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LAGS = [4, 8, 12, 16, 20]
DECILE = 0.10
SIDE_TOTAL = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "W"
    lookback = 140

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        periods = prices.index.to_period("W")
        is_last = np.append(periods[1:] != periods[:-1], True)
        weekly = prices.loc[is_last]
        if len(weekly) < max(LAGS) + 2:
            return {}

        rets = weekly / weekly.shift(1) - 1.0
        lagged = pd.concat([rets.iloc[-1 - k] for k in LAGS], axis=1)
        lagged = lagged.replace([np.inf, -np.inf], np.nan)
        signal = lagged.mean(axis=1, skipna=False).dropna()

        n = len(signal)
        if n < 2:
            return {}
        k = max(1, math.floor(n * DECILE))

        ranked = pd.DataFrame({"sig": signal.values, "tk": signal.index.astype(str)})
        ranked = ranked.sort_values(["sig", "tk"], kind="mergesort")
        shorts = list(ranked["tk"].iloc[:k])
        longs = list(ranked["tk"].iloc[-k:])

        out: dict[str, float] = {}
        for t in shorts:
            out[t] = -SIDE_TOTAL / k
        for t in longs:
            out[t] = SIDE_TOTAL / k
        return out
