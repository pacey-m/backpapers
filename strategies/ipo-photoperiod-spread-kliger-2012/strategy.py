"""IPO ETF vs S&P 500 spread by daylight season.

Paper: Kliger, D., Gurevich, G. and Haim, A. (2012), "When chronobiology met
economics: Seasonal affective disorder and the demand for initial public
offerings", Journal of Neuroscience, Psychology, and Economics.
doi:10.1037/a0029473

Rules (meta.json "rules"):
1. Universe: IPO (Renaissance IPO ETF) and SPY. Decide at each month-end close,
   with execution at the next session's close.
2. Season definition (Northern Hemisphere photoperiod): the 'increasing
   daylight' season covers positions held during January through June; the
   'decreasing daylight' season covers July through December.
3. At the last session of each month, look at the calendar month that is about
   to start. If it is January to June, set weights IPO = +0.5 and SPY = -0.5.
4. If the upcoming month is July to December, set weights IPO = -0.5 and
   SPY = +0.5.
5. Gross exposure is always 1.0 and the position is always dollar-neutral, so
   there is no cash drag. Do not trade IPO before it has data (the ETF started
   in late 2013); the first decision is the first month-end with an IPO price
   available.

Implementation notes
* On a month-end decision the "upcoming month" is the calendar month after
  ctx.date (a decision on the last session of December uses January).
* The engine's one forced initial decision (two sessions before OOS_START) is
  not a month-end. There the positions will be held for the rest of the current
  month, so the current calendar month sets the season (simplest reading).
* If IPO (or SPY) has no price on the decision date, hold nothing. The engine's
  late-start rule normally makes this unnecessary.
* The signal uses only the calendar, so lookback is kept small.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LEG = 0.5
BRIGHT_MONTHS = range(1, 7)  # January to June: increasing daylight


class Strategy(BaseStrategy):
    universe = ["IPO", "SPY"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        last = prices.iloc[-1]
        for t in self.universe:
            if t not in prices.columns or not math.isfinite(float(last[t])):
                return {}

        if ctx.is_month_end:
            target_month = ctx.date.month % 12 + 1
        else:
            target_month = ctx.date.month

        if target_month in BRIGHT_MONTHS:
            return {"IPO": LEG, "SPY": -LEG}
        return {"IPO": -LEG, "SPY": LEG}
