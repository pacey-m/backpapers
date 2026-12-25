"""SAD seasonal stock-bond spread (Treasury vs S&P 500 futures).

Paper: Kamstra, M. J., Kramer, L. A. and Levi, M. D. (2003), "Winter Blues: A
SAD Stock Market Cycle", American Economic Review 93(1), 324-343.
doi:10.1257/000282803321455322
(The paper studies stock returns only; the Treasury leg and the spread are an
extension made in meta.json.)

Rules (meta.json "rules"):
1. On each NYSE session t, find the reference date: the date two weekdays
   (Monday to Friday, ignoring holidays) after t. This allows for the
   one-session trading delay, so the position is in place for the returns of the
   season it belongs to.
2. Classify the reference date by month and day. Autumn is 21 September to
   20 December inclusive. Winter is 21 December to 20 March inclusive, spanning
   the year end. Spring and summer is 21 March to 20 September inclusive.
3. Autumn: target weight +1.0 (notional, as a fraction of NAV) in ZN=F and -1.0
   in ES=F.
4. Winter: target weight +1.0 in ES=F and -1.0 in ZN=F.
5. Spring and summer: target weight 0 in both futures. The strategy is therefore
   out of the market about half of the year.
6. Return these target weights on every session. The two legs have equal
   notional size, with no volatility adjustment or other filter.

Implementation notes
* The reference date comes from t's calendar date alone, using numpy's default
  Monday-to-Friday week mask with no holidays. No future price rows are used.
* The signal needs no price history, so lookback is 1.
* The targets are returned on every session (never "no change"), so drift away
  from the target notional is traded back daily.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WEEKDAYS_AHEAD = 2
AUTUMN_START = (9, 21)
AUTUMN_END = (12, 20)
WINTER_START = (12, 21)
WINTER_END = (3, 20)
LEG = 1.0
STOCKS = "ES=F"
BONDS = "ZN=F"


class Strategy(BaseStrategy):
    universe = ["ES=F", "ZN=F"]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        reference = pd.Timestamp(
            np.busday_offset(ctx.date.date(), WEEKDAYS_AHEAD, roll="backward")
        )
        month_day = (reference.month, reference.day)

        if AUTUMN_START <= month_day <= AUTUMN_END:
            return {STOCKS: -LEG, BONDS: LEG}
        if month_day >= WINTER_START or month_day <= WINTER_END:
            return {STOCKS: LEG, BONDS: -LEG}
        return {STOCKS: 0.0, BONDS: 0.0}
