"""Double short of leveraged crude oil ETFs (UCO and SCO).

Paper: Guo, K. and Leung, T. (2016), "Understanding the Tracking Errors of
Commodity Leveraged ETFs", in Commodities, Energy and Environmental Finance
(Fields Institute Communications, Springer), 39-63. arXiv:1610.09404

Rules (meta.json "rules"):
1. Sell short both ETFs in equal amounts: target weight -0.5 in UCO (2x WTI
   crude oil) and -0.5 in SCO (-2x WTI crude oil), as fractions of NAV. Because
   the two leverage ratios are equal and opposite, this is the weighting that
   removes the first-order exposure to the oil price.
2. Reset both positions to -0.5 on the last session of every week, so each
   holding period is one week (normally 5 sessions).
3. The position is always on: there is no entry signal, filter, stop or
   volatility scaling. Between resets the two short positions are left to drift,
   and no other instrument is held.

Implementation notes
* rebalance = "W" makes the engine call weights() on the last session of each
  week. Every call returns the target weights, which resets both legs. The
  engine lets the positions drift in between and executes at the next
  session's close.
* The engine's one forced initial decision, before reporting starts, opens the
  position in the same way even if it is not a week-end.
* If either ticker has no price on the decision date, both weights are zero, so
  that one leg is never held alone.
* No price history is needed beyond the decision date's close (lookback = 1).
* Short fees and trading costs are charged by the engine.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LEG_WEIGHT = -0.5


class Strategy(BaseStrategy):
    universe = ["UCO", "SCO"]
    rebalance = "W"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        both_priced = all(np.isfinite(close[t]) for t in self.universe)
        target = LEG_WEIGHT if both_priced else 0.0
        return {t: target for t in self.universe}
