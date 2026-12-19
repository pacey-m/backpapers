"""January effect in Indonesian equities (EIDO proxy).

Paper: Joga (2010), "Analisis Fenomena January Effect terhadap Return Pasar di
Bursa Efek Indonesia". http://ejurnal.stie-atmabhakti.ac.id/index.php/RMA/article/view/74

Rules (meta.json "rules"):
1. Trade only EIDO, with a weight of either 1.0 or 0.0.
2. At the last session of each month, set the target weight for the coming month.
3. At the last session of December, set the EIDO weight to 1.0, so it is held
   through January.
4. At the last session of January, set the weight to 0.0 and hold cash.
5. At the last session of every other month, keep the weight at 0.0.
6. The strategy is in the market about 1 month in 12 and in cash about 11 months
   in 12. Cash earns nothing.

Implementation notes
* The weight is 1.0 exactly when the decision date falls in December and 0.0
  otherwise. With monthly rebalancing this goes long at the December month-end
  and exits at the January month-end. Every other month-end returns 0.0 while
  the strategy is already flat, so no trade takes place.
* The engine also makes one forced first decision two sessions before
  2018-01-01. That date is in late December, so the strategy enters for
  January 2018, as rule 3 intends.
* The engine executes each order at the next session's close, so entry and exit
  happen one session after the month-end.
* The signal uses only the calendar. The lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EIDO"
ENTRY_MONTH = 12
WEIGHT_IN = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        in_market = ctx.date.month == ENTRY_MONTH
        return {TICKER: WEIGHT_IN if in_market else 0.0}
