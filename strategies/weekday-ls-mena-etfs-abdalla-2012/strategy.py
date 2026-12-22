"""Weekday effect: long Friday / short Monday in MENA country ETFs.

Paper: Abdalla, S. Z. S. (2012), "Stock Return Seasonalities: Empirical
Evidence from the Egyptian Stock Market". The paper finds no day-of-week
effect in Egypt. This strategy tests the generic Monday-weak / Friday-strong
anomaly on US-listed Qatar and UAE ETFs instead.

Rules (meta.json "rules"):
1. Universe: QAT and UAE, equal weight within each position (0.5 each).
2. Run daily. A decision on date t is filled at the t+1 close and earns the
   return of session t+2.
3. Decision on a Wednesday (or the session two sessions before a Friday):
   target +0.5 QAT and +0.5 UAE. This fills at Thursday's close and earns
   Friday's return.
4. Decision on a Thursday: target -0.5 QAT and -0.5 UAE. This fills at
   Friday's close and earns Monday's return.
5. Decision on a Friday, Monday or Tuesday: target 0 in both ETFs (flat).
6. Use the calendar weekday of the decision date. If a session is missing
   because of a holiday, simply apply the weekday rule of whichever session
   dates exist.
7. Remaining capital is held in cash earning nothing. Gross exposure is at
   most 1.

Implementation notes
* Rule 3's parenthetical ("two sessions before a Friday") can disagree with
  the calendar weekday around holidays. Following rule 6, the signal uses only
  the calendar weekday of the decision date (Wednesday means long, Thursday
  means short, all other days mean flat). In holiday weeks the filled position
  may therefore earn a session other than Friday or Monday, as rule 6 accepts.
* The full target weights are returned on every decision date. On days when
  the target equals the current holding, the engine trades only the drift
  difference.
* The signal needs no price history, so lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LEG = 0.5
WEDNESDAY = 2  # DatetimeIndex.day_of_week: Monday = 0
THURSDAY = 3


class Strategy(BaseStrategy):
    universe = ["QAT", "UAE"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weekday = int(pd.Timestamp(ctx.date).day_of_week)
        if weekday == WEDNESDAY:
            w = LEG
        elif weekday == THURSDAY:
            w = -LEG
        else:
            w = 0.0
        return {t: float(w) for t in self.universe}
