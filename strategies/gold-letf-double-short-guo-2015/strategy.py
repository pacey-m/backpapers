"""Double short of leveraged gold ETFs (UGL and GLL).

Paper: Guo, K. and Leung, T. (2016), "Understanding the Tracking Errors of
Commodity Leveraged ETFs", Commodities, Energy and Environmental Finance,
Fields Institute Communications (Springer), 39-63. arXiv:1610.09404

Rules (meta.json "rules"):
1. The portfolio consists of short positions in a pair of leveraged ETFs on
   gold: UGL (2x) and GLL (-2x). The gold price itself is not used and there is
   no signal.
2. On each rebalance date set the target weight of UGL to -0.5 and of GLL to
   -0.5 (fractions of NAV, equal dollar shorts, gross exposure 1.0). The rest of
   the capital stays in cash.
3. Rebalance on the last session of each week, so each pair of shorts is held
   for about five sessions and then reset to equal weights; the weights drift
   freely in between (our choice: consecutive calendar weeks).
4. The position is always on: no entry or exit filter, no stop, no volatility
   scaling. If either fund has no price on the decision date, hold cash.

Implementation notes
* The target is returned on every decision, even when unchanged, so that the
  engine resets the drifted weights.
* "Hold cash" when a price is missing is read as a target of zero for both
  funds, which closes any open shorts.
* The engine's forced initial decision (before OOS_START, not necessarily a
  week-end) opens the same position.
* No history is needed beyond the decision date's close, so lookback = 1.
* Orders execute and borrow and trading costs are charged as the engine sets.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT_WEIGHT = -0.5


class Strategy(BaseStrategy):
    universe = ["UGL", "GLL"]
    rebalance = "W"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        if close[self.universe].isna().any():
            return {t: 0.0 for t in self.universe}
        return {t: SHORT_WEIGHT for t in self.universe}
