"""Sales-to-price value spread (revenue-weighted vs cap-weighted).

Paper: Barbee, W. C., Mukherji, S. and Raines, G. A. (1996), "Do Sales-Price and
Debt-Equity Explain Stock Returns Better than Book-Market and Firm Size?",
Financial Analysts Journal 52(2). doi:10.2469/faj.v52.n2.1980

Rules (meta.json "rules"):
1. Trade once a month, on the last session of each month.
2. Long side: hold RWL, RWK and RWJ at +1/3 of NAV each (+100% in total).
3. Short side: hold SPY, MDY and IJR at -1/3 of NAV each (-100% in total),
   matching RWL, RWK and RWJ respectively by index.
4. Reset all six positions to these target weights at every month-end. Gross
   exposure is 200% and net exposure is 0%.
5. There is no timing signal: the sales-to-price ranking is done inside the
   revenue-weighted funds, which reweight their index members by revenue on
   their own schedule.

Implementation notes
* The rules do not cover a missing price. If any of the six has no price on the
  decision date, every weight is zero, so that a long leg is never held without
  its matching short.
* The engine's one forced initial decision, before the reported period starts,
  need not be a month-end. It gets the same target weights.
* No price history is used beyond the decision date's close, so lookback = 1.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_LEGS = ["RWL", "RWK", "RWJ"]
SHORT_LEGS = ["SPY", "MDY", "IJR"]
LEG_WEIGHT = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["RWL", "RWK", "RWJ", "SPY", "MDY", "IJR"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        if close[self.universe].isna().any():
            return {t: 0.0 for t in self.universe}
        target = {t: LEG_WEIGHT for t in LONG_LEGS}
        target.update({t: -LEG_WEIGHT for t in SHORT_LEGS})
        return target
