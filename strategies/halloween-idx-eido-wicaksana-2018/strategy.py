"""Halloween effect on Indonesian equities (EIDO).

Paper: Wicaksana, S. B. and Asandimitra, N. (2018), "Halloween Effect in
Indonesia Stock Exchange", International Journal of Academic Research in
Accounting, Finance and Management Sciences 8(3), 118-127.
doi:10.6007/ijarafms/v8-i3/4545

Rules (meta.json "rules"):
1. Trade only EIDO, once per month at the last NYSE session of the month, with
   the position taking effect at the next session's close under the engine's
   timing.
2. At month-end of October, November, December, January, February and March,
   set the EIDO weight to +1.0 (so the position is held through
   November-April).
3. At month-end of April, May, June, July, August and September, set the
   weight to 0 (cash, earning nothing).
4. No leverage and no shorting. The strategy is expected to be out of the
   market about 50% of the time.

Implementation notes
* The signal depends only on the calendar month of the decision date
  (ctx.date.month); prices are not used.
* The engine's one forced initial decision (two sessions before OOS_START) is
  not a month-end. The same month rule is applied there using that date's
  month (late December, so EIDO is held), which is the simplest reading.
* The weight is re-sent at each month-end; once it equals the drifted
  holding of a single-asset 100% position, the engine trades only the tiny
  difference, if any.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EIDO"
LONG_MONTHS = {10, 11, 12, 1, 2, 3}
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["EIDO"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month = int(ctx.date.month)
        weight = LONG_WEIGHT if month in LONG_MONTHS else 0.0
        return {TICKER: float(weight)}
