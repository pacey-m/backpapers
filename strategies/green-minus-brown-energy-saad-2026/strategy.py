"""Green-minus-Brown U.S. energy long-short (clean energy vs fossil ETFs).

Paper: Saad, S. and Khan, M. (2026), "Green alpha or brown risk? Environmental
pillar scores and multifactor asset pricing evidence from U.S. energy
portfolios", Global Environmental Change Advances. doi:10.1016/j.gecadv.2026.100049

Rules (meta.json "rules"):
1. Universe: long leg ICLN, PBW and QCLN; short leg XLE and XOP.
2. On the last session of each month, set target weights: +1/3 each on ICLN,
   PBW and QCLN (long leg total +1.0 of NAV) and -0.5 each on XLE and XOP
   (short leg total -1.0 of NAV).
3. Gross exposure is 2.0 and net exposure is 0. There is no signal: the weights
   are reset to these targets at every month-end, which rebalances away the
   drift of the previous month.
4. No cash position beyond the margin implied by the dollar-neutral
   long-short book.

Implementation notes
* rebalance = "M": the engine calls weights on each month's last session, and
  the fixed targets are returned every time (also on the engine's forced first
  decision, which is not a month-end).
* There is no signal, so prices are not used; lookback is minimal. The targets
  are returned unchanged even if a price is missing; the engine handles
  execution.
* Gross exposure is exactly 2.0, the engine's maximum.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_LEG = ["ICLN", "PBW", "QCLN"]
SHORT_LEG = ["XLE", "XOP"]
LONG_WEIGHT = 1.0 / 3.0
SHORT_WEIGHT = -0.5


class Strategy(BaseStrategy):
    universe = ["ICLN", "PBW", "QCLN", "XLE", "XOP"]
    rebalance = "M"
    lookback = 2

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        targets = {t: float(LONG_WEIGHT) for t in LONG_LEG}
        targets.update({t: float(SHORT_WEIGHT) for t in SHORT_LEG})
        return targets
