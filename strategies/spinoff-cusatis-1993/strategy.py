"""Spin-off stocks hedged with mid-caps.

Paper: Cusatis, P. J., Miles, J. A. and Woolridge, J. R. (1993), "Restructuring
through spinoffs", Journal of Financial Economics 33(3), 293-311.
doi:10.1016/0304-405x(93)90009-z

Rules (meta.json "rules"):
1. At the last session of each month, set the target weight of CSD (spin-off
   stock ETF) to +1.0 (100% of NAV long).
2. At the same time, set the target weight of MDY (S&P MidCap 400 ETF) to -1.0
   (100% of NAV short) as the hedge against general stock market movements.
3. There is no timing filter: both legs are held at all times and reset to these
   weights every month-end. Gross exposure is 2.0 and net exposure is zero.
4. If either ETF has no price on the decision date, hold no position in either.

Implementation notes
* "No price on the decision date" means a missing value in the last row of
  ``prices``. Both weights are then set to 0, which closes any open position.
* The engine's one forced initial decision, two sessions before OOS_START, is not
  a month-end. It gets the same target weights, so the portfolio is invested when
  reporting starts.
* No signal is computed, so lookback is a single row.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TICKER = "CSD"
SHORT_TICKER = "MDY"
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["CSD", "MDY"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        latest = prices.iloc[-1]
        if pd.isna(latest[LONG_TICKER]) or pd.isna(latest[SHORT_TICKER]):
            return {LONG_TICKER: 0.0, SHORT_TICKER: 0.0}
        return {LONG_TICKER: LONG_WEIGHT, SHORT_TICKER: SHORT_WEIGHT}
