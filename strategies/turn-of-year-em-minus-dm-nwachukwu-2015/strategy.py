"""Turn-of-year emerging-minus-developed equity spread.

Paper: Nwachukwu, J. C. and Shitta, O. (2015), "Testing the weak-form
efficiency of stock markets: A comparative study of emerging and
industrialised economies", International Journal of Emerging Markets.
doi:10.1108/ijoem-07-2013-0115

Rules (meta.json "rules"):
1. Decide each session (daily rebalance) using the calendar date of the
   decision session.
2. Window: from the last NYSE session of December through the last NYSE
   session of January of the following year. The first session in which the
   target applies is the one whose signal is generated at the last December
   session.
3. Inside the window: target weights EEM +0.5 and EFA -0.5 (gross exposure 1.0).
4. Outside the window: all weights 0 (flat, cash earns nothing).
5. At the last session of January, set both weights to 0.
6. The strategy is in the market roughly one month a year.

Implementation notes
* A decision date is "in the window" when it is the last session of December
  or any January session before the last one (ctx.is_month_end gives "last
  session of the month" from the published NYSE calendar). On those dates the
  target is EEM +0.5 / EFA -0.5; on every other date (including the last
  January session) the target is flat.
* The window is treated as an entry/exit rule: the spread is entered at the
  last December session and closed at the last January session. While inside
  the window and already holding the spread (long EEM, short EFA), the
  strategy returns None so the legs drift with prices rather than being
  re-traded back to exactly +/-0.5 every session.
* No price history is needed; lookback = 5 is only a formality.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG = "EEM"
SHORT = "EFA"
LEG_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["EEM", "EFA"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        month = ctx.date.month
        in_window = (month == 12 and ctx.is_month_end) or (
            month == 1 and not ctx.is_month_end
        )
        if not in_window:
            return {LONG: 0.0, SHORT: 0.0}

        holding = (
            ctx.holdings.get(LONG, 0.0) > 0.0 and ctx.holdings.get(SHORT, 0.0) < 0.0
        )
        if holding:
            return None
        return {LONG: LEG_WEIGHT, SHORT: -LEG_WEIGHT}
