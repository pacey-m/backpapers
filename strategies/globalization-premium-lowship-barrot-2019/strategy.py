"""Globalization risk premium: low-shipping-cost minus high-shipping-cost industries.

Paper: Barrot, J.-N., Loualiche, E. and Sauvagnat, J. (2019), "The Globalization
Risk Premium", The Journal of Finance. doi:10.1111/jofi.12780

Rules (meta.json "rules"):
1. Universe is fixed. Low-shipping-cost (high globalization exposure) leg: SMH,
   IHI, IBB. High-shipping-cost leg: XLB, XME.
2. At each month-end, set target weights of +0.5/3 in each of SMH, IHI and IBB,
   and -0.5/2 in each of XLB and XME. Gross exposure is 1 and net exposure is 0.
3. Rebalance to these weights monthly; trades execute at the next session's
   close. There is no other signal.

Implementation notes
* The weights are static and use no price information. They are returned at
  every decision, including the engine's forced first decision, which is not a
  month-end. Holdings drift between month-ends and are reset to the targets at
  each rebalance.
* The extraction note says to skip the first decision if a ticker lacks data.
  The engine never passes a missing price (a late-listed ticker delays the start
  instead), so no such check is needed.
* lookback = 2 sessions, the minimum, because no signal is computed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_LEG = ["SMH", "IHI", "IBB"]
SHORT_LEG = ["XLB", "XME"]
LEG_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = ["SMH", "IHI", "IBB", "XLB", "XME"]
    rebalance = "M"
    lookback = 2

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {t: LEG_GROSS / len(LONG_LEG) for t in LONG_LEG}
        out.update({t: -LEG_GROSS / len(SHORT_LEG) for t in SHORT_LEG})
        return out
