"""Static smart-beta factor ETF basket hedged against the market.

Paper: Kahn, R. N. and Lemmon, M. L. (2015), "Smart Beta: The Owner's Manual",
The Journal of Portfolio Management 41(2), 76-83. doi:10.3905/jpm.2015.41.2.076

Rules (meta.json "rules"):
1. At each month-end, set the target weight of each of MTUM, QUAL, USMV and
   VLUE to +25%.
2. Set the target weight of SPY to -100%.
3. Gross exposure is therefore 200% (long 100%, short 100%), the engine maximum.
4. No signal or filter is used and positions are rebalanced to these weights
   every month-end.
5. Cash earns nothing.

Implementation notes
* The weights are constant, so ``prices`` is not used. A small lookback is
  enough; the engine's forced initial decision (not a month-end) gets the same
  weights.
* Between month-ends the holdings drift with prices, as the engine does for
  every strategy; they are reset to the targets at each month-end.
* Gross exposure at each rebalance is exactly 2.0 (0.25 * 4 + 1.0).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FACTOR_ETFS = ["MTUM", "QUAL", "USMV", "VLUE"]
FACTOR_WEIGHT = 0.25
HEDGE_TICKER = "SPY"
HEDGE_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["MTUM", "QUAL", "USMV", "VLUE", "SPY"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: FACTOR_WEIGHT for t in FACTOR_ETFS}
        target[HEDGE_TICKER] = HEDGE_WEIGHT
        return target
