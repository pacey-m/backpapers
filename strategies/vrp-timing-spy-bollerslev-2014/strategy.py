"""Variance risk premium timing of high-yield credit.

Paper: Bollerslev, T., Marrone, J., Xu, L. and Zhou, H. (2014), "Stock Return
Predictability and Variance Risk Premia: Statistical Inference and
International Evidence", Journal of Financial and Quantitative Analysis.
doi:10.1017/s0022109014000453

Rules (meta.json "rules"):
1. Decide once a month, on the last NYSE session of each month.
2. Realised variance at a month-end is the sum of the squared daily log returns
   of ^GSPC, in percent, over the last 21 sessions up to and including that day.
3. Implied variance at the same month-end is the ^VIX close squared and divided
   by 12, which puts it in the same monthly percent-squared units. The variance
   risk premium (VRP) is implied variance minus realised variance.
4. The signal at a month-end is 1 if its VRP is strictly above the median of the
   24 most recent month-end VRP values, including its own (our choice of
   threshold), and 0 otherwise. A high premium predicts higher returns.
5. Following the four-month horizon at which predictability peaks, the exposure E
   is the simple average of the signals of the current and the three previous
   month-ends, so each signal is held for four months with a quarter of the
   capital (our choice of overlapping construction). E can be 0, 0.25, 0.5,
   0.75 or 1.
6. Trade the signal on high-yield credit instead of the paper's stock index (our
   choice): set the HYG weight to +E and the IEF weight to -0.5 times E, a fixed
   approximate duration hedge (our choice). ^VIX and ^GSPC always have zero
   weight. When E is 0 hold no position. E is expected to average about one half.

Implementation notes
* A month-end is the last row of each calendar month in the price window. The
  decision date is the latest one. (On the engine's forced initial decision,
  which is not a month-end, the latest close stands in for the current one.)
* Four signals, each with its own 24-value median ending at that signal's
  month-end, need 27 month-end VRP values. If fewer are available (or any of
  them is missing), all weights are zero.
* A missing ^VIX close is forward-filled from the previous session.
* lookback = 600 sessions covers 27 month-ends plus the 22 ^GSPC closes behind
  the earliest one.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RV_SESSIONS = 21
MEDIAN_MONTHS = 24
HOLD_MONTHS = 4
MONTHS_NEEDED = MEDIAN_MONTHS + HOLD_MONTHS - 1
HEDGE_RATIO = 0.5


class Strategy(BaseStrategy):
    universe = ["HYG", "IEF", "^VIX", "^GSPC"]
    rebalance = "M"
    lookback = 600

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weights = {ticker: 0.0 for ticker in self.universe}

        log_returns = 100.0 * np.log(prices["^GSPC"]).diff()
        realised = (log_returns ** 2).rolling(RV_SESSIONS, min_periods=RV_SESSIONS).sum()
        implied = prices["^VIX"].ffill() ** 2 / 12.0
        vrp = implied - realised

        month_ends = prices.index.to_series().groupby(prices.index.to_period("M")).last()
        monthly_vrp = vrp.loc[pd.DatetimeIndex(month_ends)].iloc[-MONTHS_NEEDED:]
        if len(monthly_vrp) < MONTHS_NEEDED or bool(monthly_vrp.isna().any()):
            return weights

        median = monthly_vrp.rolling(MEDIAN_MONTHS, min_periods=MEDIAN_MONTHS).median()
        signals = monthly_vrp.iloc[-HOLD_MONTHS:] > median.iloc[-HOLD_MONTHS:]
        exposure = float(signals.sum()) / HOLD_MONTHS

        if exposure > 0.0:
            weights["HYG"] = exposure
            weights["IEF"] = -HEDGE_RATIO * exposure
        return weights
