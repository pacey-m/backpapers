"""Value minus growth spread in the US (ETF proxies).

Paper: Neves, M. E., Pinto, M. A., Fernandes, C. and Vieira, E. F. S. (2021),
"Value and growth stock returns: international evidence (JES)", International
Journal of Accounting and Information Management. doi:10.1108/ijaim-05-2021-0097

Rules (meta.json "rules"):
1. Universe of two US style pairs: (IWD value, IWF growth) and (IVE value,
   IVW growth).
2. At each month-end, set weight +25% in IWD, -25% in IWF, +25% in IVE, -25%
   in IVW. Gross exposure is 100%, net exposure is zero.
3. Hold until the next month-end rebalance; the rest is cash earning nothing.
4. EWJ, EZU and VGK are not traded; weights are always 0 (kept out of the
   signal).

Implementation notes
* The weights are static and need no price history, so ``prices`` is not used.
* EWJ, EZU and VGK stay in ``universe`` because it must match
  meta.instruments; they always get weight 0.
* The engine's forced initial decision (not a month-end) sets the same weights,
  so the spread is in place when reporting starts.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LEG = 0.25
TARGET = {
    "IWD": LEG,
    "IWF": -LEG,
    "IVE": LEG,
    "IVW": -LEG,
    "EWJ": 0.0,
    "EZU": 0.0,
    "VGK": 0.0,
}


class Strategy(BaseStrategy):
    universe = ["IWD", "IWF", "EWJ", "EZU", "VGK", "IVE", "IVW"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {t: float(TARGET[t]) for t in self.universe}
