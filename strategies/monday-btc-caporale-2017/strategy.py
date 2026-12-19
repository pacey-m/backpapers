"""Bitcoin Monday effect: hold BTC-USD for the Monday return only.

Paper: Caporale, G. M. and Plastun, A. (2018), "The Day of the Week Effect in
the Crypto Currency Market", Finance Research Letters.
doi:10.1016/j.frl.2018.11.012

Rules (meta.json "rules"):
1. Decide on every UTC calendar day using the BTC-USD daily close.
2. On each Sunday (UTC), target weight +1.0 in BTC-USD. The trade fills at the
   next session's close, which is Monday's close, so the position captures
   Monday-close to Tuesday-close only if it is held through Monday. To hold the
   Monday return, the target on Sunday must therefore already be set one day
   earlier: set weight +1.0 on Saturday's decision (filled at Sunday's close)
   and set weight 0 on Monday's decision (filled at Tuesday's close... see notes).
3. Implemented as: on Saturday and Sunday decisions hold weight +1.0 (so the
   position is in place from Sunday close and Monday's return is earned by
   Monday's close). On Monday's decision set weight 0 (filled at Tuesday's
   close) unless the exit should be earlier; on Tuesday through Friday
   decisions hold weight 0.
4. Concretely: weight = 1.0 if the decision day is Sunday, otherwise 0.0,
   accepting the one-session execution lag. This means the position is held
   from the Monday close to the Tuesday close, which is a deviation. Never
   short, never lever.

Implementation notes
* The rules contradict each other about which decision day carries the +1.0
  target (Saturday only, Saturday and Sunday, or Sunday only). Rules 2-3, the
  summary ("hold Bitcoin only for the Monday return, Sunday close to Monday
  close"), the replication deviations ("this is the intended implementation")
  and the extraction notes all state the intent: be long exactly from Sunday's
  close to Monday's close. With the one-session execution lag that is achieved
  only by the Saturday-in, Sunday-out reading, which is implemented here:
    - Saturday (UTC) decision: weight +1.0 (fills at Sunday's close);
    - every other decision, Sunday included: weight 0.0 (the Sunday decision
      exits at Monday's close).
* Day of week comes from ctx.date on the 24/7 UTC crypto calendar
  (day_of_week: Monday = 0, ..., Saturday = 5, Sunday = 6).
* Long only, never above 100% of NAV. Expect about 52 round trips a year at
  25 bps per unit traded.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
ENTRY_DAY = 5  # Saturday decision -> filled at Sunday's close
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["BTC-USD"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.date.day_of_week == ENTRY_DAY:
            return {TICKER: WEIGHT}
        return {TICKER: 0.0}
