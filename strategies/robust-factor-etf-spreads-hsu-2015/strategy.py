"""Equal-weight portfolio of robust equity factor ETF spreads.

Paper: Hsu, J. C., Kalesnik, V. and Viswanathan, V. (2015), "A Framework for
Assessing Factors and Implementing Smart Beta Strategies", The Journal of Index
Investing 6(1), 89-97. doi:10.3905/jii.2015.6.1.089

Rules (meta.json "rules"):
1. Four factor spreads, each with weight 0.20 long and 0.20 short (gross 0.40
   per spread): value = long IWD, short IWF; size = long IWM, short SPY;
   momentum = long MTUM, short SPY; low beta = long USMV, short SPY.
2. Resulting target weights are held between rebalances: IWD +0.20, IWF -0.20,
   IWM +0.20, MTUM +0.20, USMV +0.20, SPY -0.60. Gross exposure is 1.6.
3. Rebalance on the last session of each month back to these fixed weights;
   the rest of the capital stays in cash, which earns nothing.
4. There is no timing signal, so the portfolio is always invested. The code
   needs no lookback.

Implementation notes
* The target is the sum of the four spreads, so SPY carries the three short
  legs (-0.60). The same fixed weights are returned at every decision,
  including the engine's forced initial decision (not a month-end).
* ``lookback`` must be a positive integer, so it is set to 1; prices are not
  used.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LEG = 0.20
SPREADS = [
    ("IWD", "IWF"),   # value
    ("IWM", "SPY"),   # size
    ("MTUM", "SPY"),  # momentum
    ("USMV", "SPY"),  # low beta
]


class Strategy(BaseStrategy):
    universe = ["IWD", "IWF", "IWM", "MTUM", "USMV", "SPY"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}
        for long_leg, short_leg in SPREADS:
            target[long_leg] += LEG
            target[short_leg] -= LEG
        return {t: float(w) for t, w in target.items()}
