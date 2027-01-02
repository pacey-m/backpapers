"""Moving-average rule (1, 2 days) on cocoa futures.

Paper: Boswijk, H. P., Griffioen, G. A. W. and Hommes, C. H. (2001), "Success and
failure of technical trading strategies in the cocoa futures market", Tinbergen
Institute Discussion Paper TI 2001-016/1. http://papers.tinbergen.nl/01016.pdf

Rules (meta.json "rules"):
1. Instrument: the cocoa future CJ=F, standing in for the CSCE cocoa contract.
   Decide every session using daily closing (settlement) prices P of the
   continuous back-adjusted series.
2. The rule is the basic moving-average rule with a short average of 1 day and a
   long average of 2 days, the first parameter pair of the paper's grid. No band,
   time delay, fixed holding period or stop-loss is applied.
3. The short average is today's close P(t). The long average is
   (P(t) + P(t-1)) / 2. If the short average is above the long one, the position
   is long. If it is below, the position is short. If they are equal, keep the
   previous position. Before the first unequal pair the position is flat.
4. A long position is a target weight of +1.0 in CJ=F (notional equal to NAV)
   and a short position is -1.0. The decision made with today's close is traded at
   the next session's close.

Implementation notes
* P(t) is above (P(t) + P(t-1)) / 2 exactly when P(t) > P(t-1), so the position is
  the sign of the latest non-zero change between consecutive closes.
* "Keep the previous position" is computed from the price history: the latest
  unequal pair decides. ``expanding = True`` makes the whole history available,
  so the position is carried forward from the first price.
* Missing closes are skipped, so P(t-1) is the previous available close.
* Two closes count as equal if they differ by less than a relative 1e-10. This
  only absorbs floating-point rounding in the back-adjusted series; it is far
  smaller than one price tick.
* The target weight is returned on every session, so the position is brought back
  to +1.0 or -1.0 each day.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "CJ=F"
POSITION = 1.0
ROUNDING_TOL = 1e-10


class Strategy(BaseStrategy):
    universe = ["CJ=F"]
    rebalance = "D"
    lookback = 2
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[TICKER].dropna().to_numpy(dtype=float)
        changes = np.diff(closes)
        unequal = np.flatnonzero(np.abs(changes) > ROUNDING_TOL * np.abs(closes[:-1]))
        if unequal.size == 0:
            return {TICKER: 0.0}
        return {TICKER: POSITION if changes[unequal[-1]] > 0.0 else -POSITION}
