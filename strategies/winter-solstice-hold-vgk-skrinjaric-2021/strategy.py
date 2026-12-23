"""Winter Solstice to Spring Equinox Hold (SAD_W) on European Equities.

Paper: Skrinjaric, T., Marasovic, B. and Sego, B. (2021), "Does the Croatian
Stock Market Have Seasonal Affective Disorder?", Journal of Risk and Financial
Management 14(2), 89. doi:10.3390/jrfm14020089

Rules (meta.json "rules"):
1. Each session, decide the target weight from the calendar date of that
   decision date.
2. If the date falls from 21 December through 19 March inclusive (winter
   solstice to the day before the spring equinox), the target weight in VGK
   is +1.0.
3. On all other dates the target weight is 0 and the capital sits in cash with
   no interest.
4. Trades execute at the next session's close, as the engine does by default.
5. The strategy is expected to be out of the market about 75% of the time.

Implementation notes
* The window is tested on ctx.date (the decision session's calendar date):
  in window if (month == 12 and day >= 21) or month in (1, 2) or
  (month == 3 and day <= 19). If 21 December falls on a non-session day, the
  first decision inside the window is the next session on or after it.
* The engine executes each decision at the next session's close, so the buy
  fills one session after the first in-window decision and the sale fills one
  session after the first decision on or after 20 March.
* A 100% position in a single ETF does not drift away from 1.0 of NAV, so
  returning the target every session trades only when the target changes.
* No price history is used; lookback = 1.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "VGK"
IN_WEIGHT = 1.0
START_DAY_DEC = 21   # 21 December inclusive
END_DAY_MAR = 19     # 19 March inclusive


def _in_window(date: pd.Timestamp) -> bool:
    m, d = date.month, date.day
    return (m == 12 and d >= START_DAY_DEC) or m in (1, 2) or (m == 3 and d <= END_DAY_MAR)


class Strategy(BaseStrategy):
    universe = ["VGK"]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {TICKER: IN_WEIGHT if _in_window(ctx.date) else 0.0}
