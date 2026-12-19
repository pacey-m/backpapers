"""Bitcoin long in February, March and October (month-of-year seasonality).

Paper: Hamurcu, C. (2022), "Examining The Existence Of Day-Of-Week And
Month-Of-Year Anomalies In Bitcoin", Kirklareli Universitesi Iktisadi ve Idari
Bilimler Fakultesi Dergisi 11(1), 162-183. doi:10.53306/klujfeas.1062270

Rules (meta.json "rules"):
1. Universe: BTC-USD only, daily UTC sessions including weekends.
2. On each daily decision date, look at the calendar month of the NEXT session
   (the day on which the new position will be held). Since trades fill at the
   next session's close, apply the signal on the decision date t as: target
   weight is 1.0 if the month of date t+1 is February, March or October;
   otherwise 0.
3. Simpler equivalent: enter at the close of the last day of the month before
   February, March (continuous) and October, and exit at the close of the last
   day of March and October.
4. Concretely: weight = 1.0 on decision dates from January 31 through March 30,
   and from September 30 through October 30; weight = 0 on all other decision
   dates, including March 31 and October 31.
5. Long only, no leverage, no shorting; the idle cash earns nothing. Expected to
   be in the market about 25% of days and out about 75%.

Implementation notes
* Rules 2 and 4 agree and are implemented literally: on decision date t the
  target is 1.0 if the calendar day t + 1 (the next crypto session; every UTC
  day is a session) is in February, March or October, else 0. The extraction
  notes suggested using month(t) instead; that contradicts rules 2 and 4
  (e.g. March 31 would be 1.0 instead of 0), so the rules were followed.
* Entry/exit style: when the current position already matches the target,
  return None so nothing is traded. A 100% BTC position with no cash does not
  drift away from 100%, so this is identical to re-targeting every day.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
LONG_MONTHS = (2, 3, 10)
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        next_day = pd.Timestamp(ctx.date) + pd.Timedelta(days=1)
        want_long = next_day.month in LONG_MONTHS
        is_long = ctx.holdings.get(TICKER, 0.0) > 0.0
        if want_long == is_long:
            return None
        return {TICKER: WEIGHT if want_long else 0.0}
