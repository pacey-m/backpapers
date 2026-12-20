"""January effect in Indonesian large caps (EIDO).

Paper: Ratrini, G. A. and Suartana, I. W. (2021), "January Effect di Indonesia
Periode 2017 - 2019", E-Jurnal Akuntansi 31(3), 756-768.
doi:10.24843/eja.2021.v31.i03.p18

Rules (meta.json "rules"):
1. Decision on the last session of each month (monthly rebalance).
2. If the month just ending is December, set the EIDO weight to +1.0 (fully
   long) from the next session's close.
3. At the last session of January, and at every other month-end, set the EIDO
   weight to 0 (cash, no interest).
4. The strategy is therefore long EIDO only from the December month-end close
   to the January month-end close, and in cash otherwise. It is out of the
   market about 11 of 12 months.
5. No shorting and no leverage.

Implementation notes
* The signal depends only on the calendar: at a month-end decision the weight
  is 1.0 if the decision date's month is December, else 0.0. Prices are not
  used.
* The engine's one forced initial decision (two sessions before OOS_START, in
  late December 2017) is not a month-end. Since the rules only open the long
  position at the December month-end, that decision holds cash (weight 0); the
  December 2017 month-end decision then opens the position as the rules say.
* Orders execute at the next session's close (engine EXEC_LAG), so the position
  is held from the session after the December month-end to the session after
  the January month-end.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

ENTRY_MONTH = 12  # December month-end: go long for January
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["EIDO"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.is_month_end and ctx.date.month == ENTRY_MONTH:
            return {"EIDO": LONG_WEIGHT}
        return {"EIDO": 0.0}
