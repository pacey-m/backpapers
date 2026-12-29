"""Bitcoin Monday effect.

Paper: Caporale, G. M. and Plastun, A. (2019), "The Day of the Week Effect in
the Crypto Currency Market", Finance Research Letters.
doi:10.1016/j.frl.2018.11.012

Rules (meta.json "rules"):
1. Trade only Bitcoin (BTC-USD), long only. Each week, open a long position at
   the start of Monday (UTC), which is the Sunday daily close. Because orders
   execute at the next session's close, the decision dated Saturday sets the
   target weight to 1.0.
2. Close the position at the end of the same Monday, at the Monday daily close:
   the decision dated Sunday sets the target weight to 0.
3. On the decisions dated Monday through Friday the target weight is 0, so the
   capital is in cash from the Monday close to the Sunday close. The strategy is
   out of the market about six days in seven.
4. While long, hold 100% of NAV in Bitcoin (our choice). There is no signal
   filter, stop-loss, profit target or volatility scaling.

Implementation notes
* The only input is the calendar weekday of the decision date (Monday = 0,
  ..., Sunday = 6). Saturday (5) targets 1.0 and every other day targets 0.
  With the one-session execution lag, the position is held from the Sunday
  close to the Monday close.
* No price history is used, so lookback = 1. The engine's forced initial
  decision follows the same weekday rule.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
SIGNAL_WEEKDAY = 5  # Saturday: the order fills at the Sunday close
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["BTC-USD"]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        is_signal_day = ctx.date.day_of_week == SIGNAL_WEEKDAY
        return {TICKER: LONG_WEIGHT if is_signal_day else 0.0}
