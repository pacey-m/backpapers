"""January large-cap value-minus-growth spread.

Paper: Chou, J., Das, P. and Rao, S. P. U. (2011), "The value premium and the
January effect", Managerial Finance. doi:10.1108/03074351111134727

Rules (meta.json "rules"):
1. Universe: IVE (large-cap value) and IVW (large-cap growth). Monthly
   rebalance on the last session of each month.
2. On the last session of December, set weights to +1.0 IVE and -1.0 IVW
   (gross 2). These execute at the next session's close and are held through
   January.
3. On the last session of January, set both weights to 0. Hold cash (zero
   weight) on all other month-ends.
4. Expected to be invested about one month in twelve, so it is out of the
   market about 90% of the time.

Implementation notes
* The spread is entered only when the decision date is in December and is the
  last session of its month (``ctx.is_month_end``). Every other decision
  returns zero weights. The January month-end therefore closes the position,
  and the other month-ends keep the portfolio in cash.
* The engine's one forced initial decision, two sessions before 2018-01-01,
  falls in December but is not the last session of the month. It returns zero
  weights, and the true December 2017 month-end decision a few sessions later
  opens the spread.
* The rules use no price signal, so ``prices`` is not read. ``lookback`` is
  kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

ENTRY_MONTH = 12
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["IVE", "IVW"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.date.month == ENTRY_MONTH and ctx.is_month_end:
            return {"IVE": LONG_WEIGHT, "IVW": SHORT_WEIGHT}
        return {"IVE": 0.0, "IVW": 0.0}
