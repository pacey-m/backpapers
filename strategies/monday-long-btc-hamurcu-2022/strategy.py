"""Bitcoin long-Monday day-of-week effect.

Paper: Hamurcu, C. (2022), "Examining The Existence Of Day-Of-Week And
Month-Of-Year Anomalies In Bitcoin", Kirklareli Universitesi Iktisadi ve Idari
Bilimler Fakultesi Dergisi 11(1), 162-183. doi:10.53306/klujfeas.1062270

Rules (meta.json "rules"):
1. Universe: BTC-USD only, on the 24/7 UTC calendar. A session's return is the
   change from the previous 24:00 UTC close to this session's 24:00 UTC close.
2. Target the return of Monday (UTC calendar day): the position must be held
   from the Sunday close to the Monday close.
3. Because orders fill at the next session's close, the decision is made on
   Saturday. On a decision date that is a Saturday, set the BTC-USD weight to
   +1.0; the fill occurs at Sunday's close.
4. On every other decision date (Sunday through Friday) set the weight to 0.
   The Sunday decision therefore exits at Monday's close, after the Monday
   return has been earned.
5. No shorting, no leverage, and no signal other than the weekday. Cash earns
   nothing. The strategy is invested about one day per week (about 14% of the
   time).

Implementation notes
* The weekday is taken from the decision date ``ctx.date`` (a UTC calendar day)
  with ``day_of_week`` (Monday = 0, Saturday = 5).
* The weight is returned explicitly on every decision date. Re-sending 0 while
  flat trades nothing, so it costs nothing.
* No price history is needed for the signal; lookback = 2 is only a minimal
  window.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
SATURDAY = 5
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 2

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if int(ctx.date.day_of_week) == SATURDAY:
            return {TICKER: LONG_WEIGHT}
        return {TICKER: 0.0}
