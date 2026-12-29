"""Turn of the month, held only in market uptrends.

Paper: Mthembu, S. (2026), "Six Remixed Anomalies, One Frozen Test:
Volatility-Managed Momentum with a Bear-Market Switch Survives; the Turn of the
Month Does Not", Zenodo. doi:10.5281/zenodo.24629009

Rules (meta.json "rules"):
1. Trade SPY only. The target weight is either 100% of NAV or 0%, with no
   leverage and no short positions.
2. The holding window covers the daily returns of 4 sessions: the last NYSE
   session of a month (k = 1) and the first 3 sessions of the following month
   (j = 3). The position is therefore bought at the close of the second-to-last
   session of the month and sold at the close of the third session of the next
   month.
3. Trend filter: on each decision date, SPY is in an uptrend if its adjusted
   close that day is strictly above the simple average of its last 200 daily
   adjusted closes, including that day.
4. Decide every day using closes up to that day, with the order executed at the
   next session's close. The target is 100% SPY if the decision date is the
   third-to-last, second-to-last or last NYSE session of a month, or the first
   session of a month, and the trend filter holds on that date. These decisions
   cover exactly the 4 returns of the window.
5. On every other date, or whenever the trend filter fails, the target is 0% and
   the money stays in cash.

Implementation notes
* The position of the decision date within its month comes from the engine's
  NYSE calendar: ctx.sessions_left_in_month <= 2 marks the last three sessions
  and ctx.session_of_month == 1 the first one. No future price rows are used and
  no separate holiday calendar is built.
* The one-session execution delay is the engine's, so no extra lag is added.
* An explicit weight (1.0 or 0.0) is returned on every date.
* With fewer than 200 closes available the target is 0%.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TREND_WINDOW = 200
# Sessions remaining after the decision date: 2, 1 or 0 = the last three sessions.
MAX_SESSIONS_LEFT = 2
# The only early-month decision date that targets SPY.
FIRST_SESSION = 1


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "D"
    lookback = TREND_WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        in_window = (
            ctx.sessions_left_in_month <= MAX_SESSIONS_LEFT
            or ctx.session_of_month == FIRST_SESSION
        )
        if not in_window:
            return {"SPY": 0.0}

        closes = prices["SPY"].dropna()
        if len(closes) < TREND_WINDOW:
            return {"SPY": 0.0}

        average = float(closes.iloc[-TREND_WINDOW:].mean())
        uptrend = float(closes.iloc[-1]) > average
        return {"SPY": 1.0 if uptrend else 0.0}
