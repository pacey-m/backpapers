"""Day-of-the-week effect in G10 currency pairs (Indian rupee study proxy).

Paper: Kumar, S. and Pathak, R. (2016), "Do the calendar anomalies still exist?
Evidence from Indian currency market", Managerial Finance.
doi:10.1108/mf-05-2015-0146

Rules (meta.json "rules"):
1. Pairs: EUR_USD, GBP_USD, USD_JPY. The basket is long EUR and GBP and long JPY
   against USD, so the USD_JPY weight has the opposite sign to the EUR_USD and
   GBP_USD weights.
2. Rebalance daily at the close of each weekday session. The position set on a
   decision date is traded at the next session's close.
3. Because of the one-session execution lag, the weekday of the decision
   determines the sign: on Monday, Thursday and Friday decisions the basket is
   long (target weight +1/3 in EUR_USD, +1/3 in GBP_USD, -1/3 in USD_JPY). These
   positions are held through the Monday, Tuesday and Wednesday returns.
4. On Tuesday and Wednesday decisions the basket is short (target weight -1/3 in
   EUR_USD, -1/3 in GBP_USD, +1/3 in USD_JPY). These positions are held through
   the Thursday and Friday returns.
5. Gross exposure is 1. There is no other filter and no cash allocation.

Implementation notes
* The forex calendar has one session per weekday (holidays included), so the
  decision's weekday is that of the decision date (0 = Monday ... 4 = Friday).
  It is read from ctx.date with a plain integer lookup; no price computation is
  done, so each call is constant time.
* The target weights are returned at every daily decision, as rule 2 says
  ("rebalance daily"), so any small drift from the 1/3 targets is traded back
  each session; the main trades are the sign flips at Tuesday and Thursday
  decisions.
* A non-weekday decision date cannot occur on the forex calendar; if it did,
  the strategy would hold nothing ({}).
* Prices are not used for the signal; lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LEG = 1.0 / 3.0
# Sign of the foreign-currency basket by decision weekday (0 = Monday).
SIGN_BY_WEEKDAY = (1.0, -1.0, -1.0, 1.0, 1.0)


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "GBP_USD", "USD_JPY"]
    rebalance = "D"
    lookback = 10

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weekday = int(pd.Timestamp(ctx.date).day_of_week)
        if weekday < 0 or weekday > 4:
            return {}
        sign = SIGN_BY_WEEKDAY[weekday]
        return {
            "EUR_USD": float(sign * LEG),
            "GBP_USD": float(sign * LEG),
            "USD_JPY": float(-sign * LEG),
        }
