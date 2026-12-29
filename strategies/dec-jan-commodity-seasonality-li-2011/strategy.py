"""December-January seasonality applied to commodity futures.

Paper: Li, B., Liu, B., Bianchi, R. J. and Su, J.-J. (2011), "Monthly
seasonality in currency returns: 1972-2010", JASSA - The Finsia Journal of
Applied Finance. http://hdl.handle.net/10072/42725
(The paper studies currencies only; applying its calendar rule to commodity
futures is a transfer, not a result the authors reported.)

Rules (meta.json "rules"):
1. Trade eight commodity futures (GC=F, SI=F, HG=F, PL=F, CL=F, HO=F, ZC=F,
   ZS=F), each with the same absolute weight of 1/8 of NAV whenever a position
   is on, so gross exposure is 100% (our choice of markets and weights).
2. December: be long all eight (+1/8 each) from the close of the last session of
   November to the close of the last session of December. To achieve this,
   decide on the second-to-last NYSE session of November, so the trade fills at
   the last close of the month.
3. January: be short all eight (-1/8 each) from the close of the last session of
   December to the close of the last session of January. Decide on the
   second-to-last NYSE session of December, so the position flips at the year's
   last close.
4. February to November: hold no position. Decide on the second-to-last NYSE
   session of January to close everything at January's last close. On all other
   days make no change, so weights are not rebalanced within a month. The
   strategy is out of the market about ten months a year.

Implementation notes
* The second-to-last NYSE session of a month is the day with
  ctx.sessions_left_in_month == 1 (taken from the published NYSE calendar).
* A trade decided at t fills at the close of t+1 and first earns the return to
  the close of t+2. The target side is set by the month of session t+2: this
  month if at least two sessions remain in it, otherwise the next month.
  December is long, January is short, every other month is flat.
* Outside the three switch dates, a strategy that holds nothing (for example at
  the first decision of a backtest) enters the position for the month of t+2 if
  that is December or January. This is the extraction step's reading of rules
  2 and 3. Otherwise nothing changes.
* A market with no price on the decision date gets weight 0; the others stay
  at 1/8.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 1.0 / 8.0
SWITCH_MONTHS = (11, 12, 1)
SIDE_BY_MONTH = {12: 1.0, 1: -1.0}  # month earned -> long or short; others flat


class Strategy(BaseStrategy):
    universe = ["GC=F", "SI=F", "HG=F", "PL=F", "CL=F", "HO=F", "ZC=F", "ZS=F"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        month = ctx.date.month
        is_switch = ctx.sessions_left_in_month == 1 and month in SWITCH_MONTHS
        if not is_switch and ctx.holdings:
            return None

        earned_month = month if ctx.sessions_left_in_month >= 2 else month % 12 + 1
        side = SIDE_BY_MONTH.get(earned_month, 0.0)
        if not is_switch and side == 0.0:
            return None

        last = prices.iloc[-1]
        return {t: (side * SLICE if pd.notna(last[t]) else 0.0) for t in self.universe}
