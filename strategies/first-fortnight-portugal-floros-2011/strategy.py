"""First-fortnight-of-month effect on Iberian equities.

Paper: Floros, C. (2011), "On the relationship between weather and stock
market returns", Studies in Economics and Finance. doi:10.1108/10867371111110525

Rules (meta.json "rules"):
1. Decide each trading day (daily rebalance). Orders fill at the next
   session's close.
2. On decision date d, set the EWP weight to 1.0 if d is the last session of
   its calendar month, or if the calendar day-of-month of d is 14 or less.
   Otherwise set it to 0 (cash).
3. As a result the position earns the closes from the first session of the
   month up to the first session on or after the 15th calendar day. It is in
   cash for the rest of the month.
4. The strategy is out of the market roughly half the time. It is never short
   and never levered.
5. Cash earns nothing.

Implementation notes
* "Last session of its calendar month" is ctx.is_month_end, which comes from
  the published NYSE calendar, so using it is not look-ahead.
* The day-of-month is ctx.date.day.
* When the target state matches what is already held (fully invested and the
  target is 1.0, or flat and the target is 0), the strategy returns None.
  This trades nothing. A single fully invested position stays at 100% of NAV
  as prices drift, so the result is the same as re-sending the target weight.
* Prices are not needed for the signal. lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EWP"
LAST_DAY_OF_FIRST_FORTNIGHT = 14
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        invest = ctx.is_month_end or ctx.date.day <= LAST_DAY_OF_FIRST_FORTNIGHT
        held = float(ctx.holdings.get(TICKER, 0.0)) != 0.0
        if invest == held:
            return None
        return {TICKER: WEIGHT if invest else 0.0}
