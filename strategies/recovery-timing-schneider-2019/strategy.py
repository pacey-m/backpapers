"""Market timing with option-recovered Sharpe ratios.

Paper: Schneider, P. G. and Trojani, F. (2019), "(Almost) Model-Free Recovery",
The Journal of Finance 74(1), 323-370. doi:10.1111/jofi.12737

Rules (meta.json "rules"):
1. Decide at the last session of each month, using daily closes of ^VIX and
   ^SKEW up to and including that day. Forward-fill missing index values and
   drop days where either index is still missing.
2. For every day t, compute the option-implied one-month variance
   v = (VIX/100)^2 / 12.
3. For every day t, compute the option-implied skewness S = (100 - SKEW) / 10.
4. The recovered expected one-month excess return of the market is mu = v. The
   recovered variance of the market return is s2 = v * d, with
   d = 1 + S * sqrt(v) - v, where d is floored at 0.25.
5. The conditional Sharpe ratio is SR = mu / sqrt(s2), which equals sqrt(v / d).
6. On each decision date, compare that day's SR with the median of the daily SR
   values over the last 504 sessions, including the decision day. If fewer than
   252 daily values are available, hold cash.
7. If SR is strictly above the median, hold 100% in SPY. Otherwise hold 0% in
   SPY and keep everything in cash.
8. ^VIX and ^SKEW always have zero weight. The rule is expected to be out of the
   market about half of the time.

Implementation notes
* lookback = 520 sessions leaves a few rows before the 504-session median window
  so that a missing value at its start can still be forward-filled.
* "The last 504 sessions" is read as the last 504 daily SR values left after
  forward-filling and dropping days with a missing index.
* The engine's one forced initial decision, before OOS_START, need not be a
  month-end; the same rule is applied on that date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MEDIAN_WINDOW = 504
MIN_VALUES = 252
D_FLOOR = 0.25


class Strategy(BaseStrategy):
    universe = ["SPY", "^VIX", "^SKEW"]
    rebalance = "M"
    lookback = 520

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        index_values = prices[["^VIX", "^SKEW"]].ffill().dropna()

        variance = (index_values["^VIX"] / 100.0) ** 2 / 12.0
        skewness = (100.0 - index_values["^SKEW"]) / 10.0
        adjustment = (1.0 + skewness * np.sqrt(variance) - variance).clip(lower=D_FLOOR)
        sharpe = np.sqrt(variance / adjustment).iloc[-MEDIAN_WINDOW:]

        spy_weight = 0.0
        if len(sharpe) >= MIN_VALUES and float(sharpe.iloc[-1]) > float(sharpe.median()):
            spy_weight = 1.0

        return {"SPY": spy_weight, "^VIX": 0.0, "^SKEW": 0.0}
