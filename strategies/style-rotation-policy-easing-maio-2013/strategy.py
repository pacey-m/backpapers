"""Small-vs-large style rotation on monetary policy easing.

Paper: Maio, P. F. (2013), "Don't Fight the Fed!", Review of Finance
(European Finance Review). doi:10.1093/rof/rft005

Rules (meta.json "rules"):
1. At each month-end decision date, take the month-end values of ^IRX (the
   13-week T-bill yield, in percent) for the current month and the previous 11
   months. Their simple average is the 12-month average.
2. Easing state: the current month-end ^IRX is strictly below the 12-month
   average. In this state, set the target weight of IWM to +0.5 and of SPY to
   -0.5.
3. Tightening state: the current month-end ^IRX is at or above the 12-month
   average. In this state, set the target weight of IWM to -0.5 and of SPY to
   +0.5.
4. The ^IRX weight is always 0. The portfolio is always dollar-neutral with
   gross exposure 1.0 and is always invested once 12 month-ends of history
   exist. Before that, hold cash.
5. Rebalance monthly. Trades fill at the next session's close.

Implementation notes
* ^IRX is a yield level, not a price: it is compared with its average directly,
  no returns are computed. Missing values are forward-filled, so each month-end
  value is the last available value on or before the month's last session.
* Month-end values are the last value of each calendar month in the window; the
  decision date's value is the last row and serves as the "current month-end"
  value. (The engine's forced initial decision, two sessions before OOS_START,
  is not a month-end; there the latest value stands in for it.)
* lookback = 300 sessions (about 14 months) always contains at least 12
  month-ends. If fewer than 12 valid month-end values exist, all weights are 0.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "^IRX"
SMALL = "IWM"
LARGE = "SPY"
AVG_MONTHS = 12
LEG = 0.5


class Strategy(BaseStrategy):
    universe = ["IWM", "SPY", "^IRX"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {SMALL: 0.0, LARGE: 0.0, SIGNAL: 0.0}
        rate = prices[SIGNAL].ffill()
        month_end = rate.groupby(rate.index.to_period("M")).last().dropna()
        if len(month_end) < AVG_MONTHS:
            return flat
        window = month_end.iloc[-AVG_MONTHS:]
        current = float(window.iloc[-1])
        average = float(window.mean())
        if current < average:
            return {SMALL: LEG, LARGE: -LEG, SIGNAL: 0.0}
        return {SMALL: -LEG, LARGE: LEG, SIGNAL: 0.0}
