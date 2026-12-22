"""Size spread during the Halloween winter window (small minus large, Nov-Apr).

Paper: Aharon, D. Y. and Qadan, M. (2019), "The Size Effect Is Alive and Well,
and Hiding behind Calendar Anomalies", The Journal of Portfolio Management.
doi:10.3905/jpm.2019.1.088

Rules (meta.json "rules"):
1. At each month-end (last NYSE session of the month), identify the calendar
   month that starts next.
2. If the next month is November, December, January, February, March or April,
   set target weights IWM = +1.0 and SPY = -1.0.
3. If the next month is May to October, set both weights to 0 (flat, cash earns
   nothing).
4. No other signal, stop or scaling is used. Trades execute at the next
   session's close under the engine's standard rule.
5. The strategy is flat about 50% of the time.

Implementation notes
* At a month-end, the "next month" is the calendar month after ctx.date's month
  (December rolls over to January).
* The engine's one forced initial decision is not a month-end. There the
  position chosen is held through the rest of the current month, so the current
  calendar month decides. This is the simplest reading of the rules. In late
  December both readings give the winter spread.
* At every month-end the targets are re-sent, so the spread is reset to +1/-1
  each month, as rule 2 sets target weights at each month-end. Between
  month-ends the legs drift with prices.
* Prices are not used. lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WINTER_MONTHS = {11, 12, 1, 2, 3, 4}
LONG_WEIGHT = 1.0    # IWM (small caps)
SHORT_WEIGHT = -1.0  # SPY (large caps)


class Strategy(BaseStrategy):
    universe = ["IWM", "SPY"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month = int(ctx.date.month)
        if ctx.is_month_end:
            month = month % 12 + 1  # the calendar month that starts next
        if month in WINTER_MONTHS:
            return {"IWM": LONG_WEIGHT, "SPY": SHORT_WEIGHT}
        return {"IWM": 0.0, "SPY": 0.0}
