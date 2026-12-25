"""Brazil Small-Minus-Big size spread.

Paper: dos Santos, J. O., Famá, R. and Mussa, A. (2012), "A adição do fator de
risco momento ao modelo de precificação de ativos dos três fatores de Fama e
French aplicado ao mercado acionário brasileiro", Revista de Gestão.
doi:10.5700/rege473

Rules (meta.json "rules"):
1. At the last session of each month, set the target weight of EWZS to +1.0
   (long, 100% of NAV).
2. At the same time, set the target weight of EWZ to -1.0 (short, 100% of NAV).
3. There is no timing signal or filter: the same two weights are set at every
   month-end, which restores the equal dollar legs after they drift. Gross
   exposure is 2 and net exposure is 0.
4. No other instruments are held.

Implementation notes
* The weights are constant, so no price history is used and lookback is 1.
* The engine's one forced initial decision (not a month-end) sets the same
  weights, so the spread is in place when reporting starts.
* The engine never passes a missing price to ``weights``, so no availability
  check is needed here.
* Borrow and trading costs are charged by the engine.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TICKER = "EWZS"
SHORT_TICKER = "EWZ"
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["EWZS", "EWZ"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {LONG_TICKER: LONG_WEIGHT, SHORT_TICKER: SHORT_WEIGHT}
