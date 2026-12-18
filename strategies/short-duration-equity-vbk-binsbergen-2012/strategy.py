"""Short-duration equity: value minus growth proxy for dividend strips.

Paper: van Binsbergen, J. H., Brandt, M. W. and Koijen, R. S. J. (2012),
"On the Timing and Pricing of Dividends", American Economic Review 102(4),
1596-1618. doi:10.1257/aer.102.4.1596

Rules (meta.json "rules"):
1. At each month-end, set the target weight of IWD to +0.5 and the target
   weight of IWF to -0.5 of NAV.
2. The spread is dollar neutral with gross exposure of 1.0.
3. There is no signal filter: the position is held continuously and
   rebalanced to these weights each month-end.
4. Execution is at the next session's close, as the engine does by default.

Implementation notes
* The weights are fixed, so the strategy needs no price history. lookback = 1
  (only the decision date's row) so trading starts as soon as both tickers
  have a price.
* The engine's forced first decision (not a month-end) also sets these weights,
  so the spread is in place when reporting starts.
* Between month-ends the two legs drift with their prices; the engine does not
  re-normalise them, matching rule 3 (rebalance only at month-end).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TICKER = "IWD"   # short-duration (value) equity
SHORT_TICKER = "IWF"  # long-duration (growth) equity
LEG_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["IWD", "IWF"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {LONG_TICKER: LEG_WEIGHT, SHORT_TICKER: -LEG_WEIGHT}
