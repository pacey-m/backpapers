"""January Effect: Russell 2000 minus S&P 500 futures spread.

Paper: Dzhabarov, C. and Ziemba, W. T. (2010), "Do Seasonal Anomalies Still
Work?", The Journal of Portfolio Management 36(3), 93-104.
doi:10.3905/jpm.2010.36.3.093

Rules (meta.json "rules"):
1. Instruments: RTY=F (traded long) and ES=F (traded short).
2. Decide daily. On each session, the target is active if the date falls
   between the first session on or after 15 December and the last session of
   January (inclusive) of the next year. Otherwise the target is flat.
3. When active, hold weight +0.5 in RTY=F and -0.5 in ES=F (gross exposure
   1.0, dollar neutral).
4. When not active, both weights are 0 (cash earns nothing).
5. Since execution is at the next session's close, the position is entered at
   the close after the first active signal day and exited at the close after
   the first inactive day. Return 'no change' on days where the target equals
   the current position.

Implementation notes
* Uses calendar dates only: a session is active when it is in December on or
  after day 15, or anywhere in January. Every session in that span is inside
  the window from "the first session on or after 15 December" to "the last
  session of January", so this is the same set of sessions.
* "Target equals the current position" is read by sign: once the spread is on
  (RTY=F held long and ES=F held short), the position is kept untouched and
  allowed to drift with prices rather than being reset to exactly +/-0.5 each
  day. When flat and inactive, nothing is traded. Any other state (for example
  only one leg held) returns the full target.
* The weights do not depend on prices, so lookback is minimal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG = "RTY=F"
SHORT = "ES=F"
LEG_WEIGHT = 0.5
START_MONTH = 12
START_DAY = 15
END_MONTH = 1


def _is_active(date: pd.Timestamp) -> bool:
    return (date.month == START_MONTH and date.day >= START_DAY) or date.month == END_MONTH


class Strategy(BaseStrategy):
    universe = ["RTY=F", "ES=F"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        long_held = ctx.holdings.get(LONG, 0.0)
        short_held = ctx.holdings.get(SHORT, 0.0)

        if _is_active(ctx.date):
            if long_held > 0.0 and short_held < 0.0:
                return None
            return {LONG: LEG_WEIGHT, SHORT: -LEG_WEIGHT}

        if long_held == 0.0 and short_held == 0.0:
            return None
        return {LONG: 0.0, SHORT: 0.0}
