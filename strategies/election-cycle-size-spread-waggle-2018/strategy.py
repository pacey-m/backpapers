"""Election-cycle seasonal size spread (IWM vs SPY).

Paper: Waggle, D. and Agrrawal, P. (2018), "Is the 'sell in May and go away'
adage the result of an election-year effect?", Managerial Finance.
doi:10.1108/mf-12-2017-0505

Rules (meta.json "rules"):
1. Instruments: IWM and SPY. Decide at the last session of each month; the new
   weights are held through the following calendar month (trades execute at
   the next session close, per the engine).
2. Let H be the calendar month being held and Y its year. Even-year Y means a
   US congressional election year.
3. If H is May-October and Y is even: weight IWM -0.5 and SPY +0.5 (short
   small caps, long large caps).
4. If H is November or December and Y is even: weight IWM +0.5 and SPY -0.5.
5. If H is January-April and Y is odd: weight IWM +0.5 and SPY -0.5. This is
   the winter half that follows an election in November of the previous even
   year.
6. Otherwise (May-October of odd years, and January-April of even years) hold
   no position: all weights 0, cash earns nothing.
7. Gross exposure is 1.0 when invested, so the position is dollar-neutral.
   Expected to be flat roughly 5 months out of 12 on average (every odd-year
   summer and every even-year Jan-Apr).

Implementation notes
* H is the calendar month after the decision date's month, and Y is H's year
  (a December decision targets January of the next year, flipping parity).
* The engine's one forced initial decision (two sessions before 2018-01-01) is
  not a month-end; it falls in late December 2017, so it also targets the next
  calendar month (January 2018), which is the month it is effectively held for.
* The full target is returned at every monthly decision; prices are not used.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LEG = 0.5
SUMMER = range(5, 11)          # May-October
LATE_WINTER = range(11, 13)    # November-December
EARLY_WINTER = range(1, 5)     # January-April


class Strategy(BaseStrategy):
    universe = ["IWM", "SPY"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month = ctx.date.month
        year = ctx.date.year
        # Holding month H = next calendar month; Y = its year.
        if month == 12:
            h_month, h_year = 1, year + 1
        else:
            h_month, h_year = month + 1, year
        even = h_year % 2 == 0

        if even and h_month in SUMMER:
            return {"IWM": -LEG, "SPY": LEG}
        if even and h_month in LATE_WINTER:
            return {"IWM": LEG, "SPY": -LEG}
        if (not even) and h_month in EARLY_WINTER:
            return {"IWM": LEG, "SPY": -LEG}
        return {"IWM": 0.0, "SPY": 0.0}
