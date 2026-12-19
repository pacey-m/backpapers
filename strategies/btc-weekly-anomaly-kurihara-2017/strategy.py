"""Bitcoin weekly anomaly: long Monday, short Tuesday.

Paper: Kurihara, Y. and Fukushima, A. (2017), "The Market Efficiency of
Bitcoin: A Weekly Anomaly Perspective", Journal of Applied Finance and
Banking 7(3).

Rules (meta.json "rules"):
1. Use BTC-USD daily closes on the UTC calendar, with decisions at each daily
   close. Trades execute at the next session's close.
2. On the close of a Sunday (UTC) set the target weight of BTC-USD to +1.0, so
   the position earns the Monday session return.
3. On the close of a Monday set the target weight to -1.0, so the position
   earns the negative of the Tuesday session return.
4. On the close of a Tuesday set the weight to 0, and keep it at 0 on
   Wednesday, Thursday, Friday and Saturday closes.
5. Expected time out of the market is about 5/7 of days. Weights are always
   -1, 0 or +1.

Implementation notes
* The weekday is taken from the UTC date of the decision session (ctx.date):
  Sunday -> +1.0, Monday -> -1.0, every other day -> 0.0. The full target is
  returned every day, as the extraction notes ask. Re-sending an unchanged
  target trades nothing and costs nothing.
* The weight map is keyed to the decision weekday, exactly as rules 2-4 say.
  The engine fills orders at the close of session t + EXEC_LAG. Rule 1 says
  that is the next session's close. If so, the position actually held over a
  given day lags the decision by that delay. For example, a Sunday decision
  filled at Monday's close earns Tuesday's return. This does not match the
  "so the position earns ..." wording in rules 2 and 3. We do not shift the
  weekdays to make up for it. The rules state the weights per decision day,
  and the code follows that literally.
* The prices themselves are not used. The lookback is kept minimal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
SUNDAY = 6   # pandas day_of_week: Monday = 0 ... Sunday = 6
MONDAY = 0
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weekday = int(pd.Timestamp(ctx.date).day_of_week)
        if weekday == SUNDAY:
            return {TICKER: LONG_WEIGHT}
        if weekday == MONDAY:
            return {TICKER: SHORT_WEIGHT}
        return {TICKER: 0.0}
