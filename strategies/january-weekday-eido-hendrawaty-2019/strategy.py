"""January weekday pattern on the Indonesia ETF (EIDO).

Paper: Hendrawaty, E. and Huzaimah, R.A.F. (2019), "Testing of January Effect,
the Day of the Week Effect, and Size Effect: a Study of LQ45 Stocks in
Indonesia Stock Exchange", Jurnal Dinamika Manajemen 10(2).
doi:10.15294/jdm.v10i2.20620

Rules (meta.json "rules"):
1. Decide once per session (daily rebalance). Trades execute at the next
   session's close, so the position is held from the next session's close to
   the following session's close.
2. Set the target weight in EIDO to +1.0 if the decision date is a Tuesday,
   Wednesday or Thursday AND the next session falls in January. Otherwise set
   the weight to 0 (cash).
3. Effect: the strategy holds EIDO over the Wednesday, Thursday and Friday
   close-to-close returns of January weeks. It is flat over Monday and Tuesday
   returns, and flat in all other months.
4. No leverage and no shorting. Cash earns nothing. Expected to be invested
   roughly 3/5 of January sessions, about 5% of all sessions.

Implementation notes
* "The next session falls in January" is read from the NYSE calendar in ctx:
  if the decision date is the last session of its month
  (sessions_left_in_month == 0) the next session is in the following month,
  otherwise it is in the same month. So the next session is in January when
  t is in January and not its last session, or t is the last session of
  December.
* The weekday is that of the decision date (Tue/Wed/Thu); holidays are not
  adjusted for, as the extraction notes specify.
* When the target is +1.0 and EIDO is already held, the position is kept
  (returns None for EIDO) instead of being re-sized back to exactly 1.0 for
  price drift, so consecutive long days do not pay small rebalancing costs.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EIDO"
LONG_WEIGHT = 1.0
LONG_WEEKDAYS = {1, 2, 3}  # Tuesday, Wednesday, Thursday (Monday = 0)


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None]:
        month = ctx.date.month
        last_of_month = ctx.sessions_left_in_month == 0
        next_in_january = (month == 1 and not last_of_month) or (month == 12 and last_of_month)
        long_day = ctx.date.day_of_week in LONG_WEEKDAYS

        if next_in_january and long_day:
            if ctx.holdings.get(TICKER, 0.0) > 0.0:
                return {TICKER: None}
            return {TICKER: LONG_WEIGHT}
        return {TICKER: 0.0}
