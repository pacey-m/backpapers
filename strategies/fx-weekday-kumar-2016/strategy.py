"""Day-of-the-week effect in currencies (long early week, short late week).

Paper: Kumar, S. and Pathak, R. (2016), "Do the calendar anomalies still exist?
Evidence from Indian currency market", Managerial Finance.
doi:10.1108/mf-05-2015-0146

Rules (meta.json "rules"):
1. The portfolio has four legs of 25% of NAV each (gross exposure 100%). Each
   leg is one foreign currency (USD, EUR, GBP, JPY) against the Australian
   dollar.
2. A 'long foreign currencies' position is: AUD_USD = -0.25, EUR_AUD = +0.25,
   GBP_AUD = +0.25, AUD_JPY = -0.25. A 'short foreign currencies' position is the
   exact opposite: AUD_USD = +0.25, EUR_AUD = -0.25, GBP_AUD = -0.25,
   AUD_JPY = +0.25.
3. The rule is evaluated every weekday session. Trades execute at the next
   session's close, so a decision made on day t sets the position that earns the
   return of the second weekday after t.
4. If the decision date is a Thursday, Friday or Monday (the return earned falls
   on a Monday, Tuesday or Wednesday), target the long foreign currencies
   position.
5. If the decision date is a Tuesday or Wednesday (the return earned falls on a
   Thursday or Friday), target the short foreign currencies position.
6. No price signal, filter or stop is used. The portfolio is always invested and
   switches direction twice a week.

Implementation notes
* The weekday is that of the decision date itself (Monday = 0). Every weekday is
  a session on the forex calendar, so holidays need no special handling.
* The full target weights are returned on every call, so positions that have
  drifted are reset to 25% each session (and the trades pay costs).
* No price history is needed, so lookback is 1.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

# Monday, Thursday and Friday decisions target the long position.
LONG_DECISION_DAYS = (0, 3, 4)
LONG_FOREIGN = {
    "AUD_USD": -0.25,
    "EUR_AUD": 0.25,
    "GBP_AUD": 0.25,
    "AUD_JPY": -0.25,
}


class Strategy(BaseStrategy):
    universe = ["AUD_USD", "EUR_AUD", "GBP_AUD", "AUD_JPY"]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        direction = 1.0 if ctx.date.day_of_week in LONG_DECISION_DAYS else -1.0
        return {pair: direction * weight for pair, weight in LONG_FOREIGN.items()}
