"""Keynes-style small-cap value tilt (small value minus large growth).

Paper: Chambers, D., Dimson, E. and Foo, J. (2015), "Keynes the Stock Market
Investor: A Quantitative Analysis", Journal of Financial and Quantitative
Analysis. doi:10.1017/s0022109015000186

Rules (meta.json "rules"):
1. At each month-end, set the target weight of IWN (iShares Russell 2000 Value)
   to +1.0 and of IWF (iShares Russell 1000 Growth) to -1.0, so gross exposure
   is 2.0 and the spread is dollar-neutral.
2. No signal is used: the position is held constantly and rebalanced back to
   +1/-1 at each month-end close.
3. Trades execute at the next session's close under the engine's standard cost
   model.

Implementation notes
* rebalance = "M": the engine calls ``weights`` on the last session of each
  month, and the constant targets are returned every time, so the drifted
  holdings are reset to +1/-1 at each month-end.
* The engine's one forced initial decision (two sessions before OOS_START) is
  usually not a month-end; the same constant targets are returned there, so the
  spread is in place when reporting starts. Prices are not used.
* Gross exposure is exactly 2.0, the engine's maximum. Between rebalances the
  legs drift with prices; the engine does not re-normalise them.
* Execution timing and costs (rule 3) are handled by the engine.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TICKER = "IWN"
SHORT_TICKER = "IWF"
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["IWN", "IWF"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {LONG_TICKER: LONG_WEIGHT, SHORT_TICKER: SHORT_WEIGHT}
