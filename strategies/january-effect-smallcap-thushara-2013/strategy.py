"""January effect in small-cap stocks (IWM proxy for the Colombo market).

Paper: Thushara, S.C. and Perera, P. (2013), "The Month of the Year Effect:
Empirical Evidence from Colombo Stock Exchange". doi:10.13140/2.1.2434.8169

Rules (meta.json "rules"):
1. Decisions are made at each month-end session (last session of the month).
2. If the month just ending is December, set the IWM weight to +1.0 (the trade
   fills at the next session's close, so the position covers January).
3. If the month just ending is January, set the IWM weight to 0 (exit to cash).
4. At every other month-end (February to November) the target weight stays 0.
5. The strategy is out of the market about 11 of 12 months. Cash earns nothing.

Implementation notes
* rebalance = "M": the engine calls ``weights`` on the last session of each
  month. The target is 1.0 when the decision date is in December and 0.0
  otherwise, which covers rules 2-4.
* The engine's one forced initial decision (two sessions before 2018-01-01) is
  not a month-end but falls in December 2017; the same rule applies there and
  sets IWM to 1.0 for January 2018, matching what the December month-end
  decision would have done.
* Re-sending 0.0 at February-November month-ends trades nothing, because the
  position is already flat.
* Prices are not used; lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "IWM"
ENTRY_MONTH = 12  # decision in December -> hold through January
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["IWM"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.date.month == ENTRY_MONTH:
            return {TICKER: LONG_WEIGHT}
        return {TICKER: 0.0}
