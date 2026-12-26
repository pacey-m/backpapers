"""Crypto day-of-the-week: long early week, short late week.

Paper: Kumar, S. and Pathak, R. (2016), "Do the calendar anomalies still exist?
Evidence from Indian currency market", Managerial Finance.
doi:10.1108/mf-05-2015-0146

Rules (meta.json "rules"):
1. The calendar is the crypto calendar: every UTC day is a session closing at
   24:00 UTC. The return of a weekday is the change from the previous day's close
   to that day's close (for example, the Monday return runs from the Sunday close
   to the Monday close).
2. The strategy is evaluated at every daily close. Because an order decided at the
   close of day t trades at the close of day t+1, the target chosen on day t is
   set by the weekday of day t+2 (calendar days, UTC), which is the first daily
   return the new position earns.
3. If day t+2 is a Monday, Tuesday or Wednesday (decision made on Saturday,
   Sunday or Monday), set a weight of +1/3 in each of BTC-USD, ETH-USD and
   LTC-USD.
4. If day t+2 is a Thursday or Friday (decision made on Tuesday or Wednesday),
   set a weight of -1/3 in each of the three coins.
5. If day t+2 is a Saturday or Sunday (decision made on Thursday or Friday), set
   all weights to 0.
6. Weights are reset to these targets every day. Gross exposure is 100% of NAV
   when invested and 0% when flat; no price signal, filter or volatility scaling
   is used.
7. The position is therefore long for three days a week, short for two and out of
   the market for two (about 29% of the time).

Implementation notes
* t is the last date in the price history. Weekdays are numbered Monday = 0 to
  Sunday = 6.
* Explicit target weights (zeros included) are returned on every call, never
  "no change", so positions are reset to target daily.
* A coin with no price on the decision date gets weight 0; the others stay at
  1/3 each.
* No price history is used as a signal, so lookback = 1.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

COIN_WEIGHT = 1.0 / 3.0
DAYS_AHEAD = 2
LONG_DAYS = (0, 1, 2)   # Monday, Tuesday, Wednesday
SHORT_DAYS = (3, 4)     # Thursday, Friday


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "LTC-USD"]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target_day = (prices.index[-1] + pd.Timedelta(days=DAYS_AHEAD)).day_of_week
        if target_day in LONG_DAYS:
            weight = COIN_WEIGHT
        elif target_day in SHORT_DAYS:
            weight = -COIN_WEIGHT
        else:
            weight = 0.0

        close = prices.iloc[-1]
        return {t: (weight if pd.notna(close[t]) else 0.0) for t in self.universe}
