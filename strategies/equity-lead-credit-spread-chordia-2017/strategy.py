"""Equity returns leading credit: SPY signal on a corporate-minus-Treasury spread.

Paper: Chordia, T., Goyal, A., Nozawa, Y., Subrahmanyam, A. and Tong, Q. (2017),
"Are Capital Market Anomalies Common to Equity and Corporate Bond Markets? An
Empirical Investigation", Journal of Financial and Quantitative Analysis.
doi:10.1017/s0022109017000515

Rules (meta.json "rules"):
1. At each month-end, compute SPY's total return over the last month, from the
   previous month-end adjusted close to the current month-end adjusted close.
2. Define the credit leg as an equal-weight mix of HYG and LQD, so each is 0.25
   of NAV when the leg is fully sized. The Treasury leg is IEF at 0.5 of NAV.
3. If SPY's 1-month return is greater than 0: weights are HYG +0.25,
   LQD +0.25, IEF -0.5.
4. If SPY's 1-month return is 0 or less: weights are HYG -0.25, LQD -0.25,
   IEF +0.5.
5. SPY always has weight 0. Hold the weights until the next month-end. Gross
   exposure is 1.0.
6. The strategy is always invested, and the long-short spread is the only
   exposure.

Implementation notes
* Month-end closes are the last adjusted close of each calendar month in the
  window. The decision date's close is the last row, so it is the "current
  month-end close"; the previous month-end close is the last close of the prior
  calendar month. (On the engine's one forced initial decision, which is not a
  month-end, the latest close stands in for the current month-end.)
* Adjusted closes include dividends, so their ratio is SPY's total return.
* If the window holds fewer than two calendar months (or the return is not
  finite), the decision is skipped (return None). With lookback = 60 sessions
  this does not happen in practice.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "SPY"
CREDIT_WEIGHT = 0.25   # each of HYG and LQD
TREASURY_WEIGHT = 0.5  # IEF


class Strategy(BaseStrategy):
    universe = ["SPY", "HYG", "LQD", "IEF"]
    rebalance = "M"
    lookback = 60

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        spy = prices[SIGNAL].dropna()
        month_end = spy.groupby(spy.index.to_period("M")).last()
        if len(month_end) < 2:
            return None
        prev_close = float(month_end.iloc[-2])
        curr_close = float(month_end.iloc[-1])
        if prev_close <= 0.0:
            return None
        ret = curr_close / prev_close - 1.0
        if not math.isfinite(ret):
            return None

        sign = 1.0 if ret > 0.0 else -1.0
        return {
            "SPY": 0.0,
            "HYG": sign * CREDIT_WEIGHT,
            "LQD": sign * CREDIT_WEIGHT,
            "IEF": -sign * TREASURY_WEIGHT,
        }
