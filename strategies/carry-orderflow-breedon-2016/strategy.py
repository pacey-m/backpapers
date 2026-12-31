"""Dollar carry trade in euro and yen.

Paper: Breedon, F., Rime, D. and Vitale, P. (2016), "Carry Trades, Order Flow,
and the Forward Bias Puzzle", Journal of Money, Credit and Banking 48(6),
1113-1134. doi:10.1111/jmcb.12328

Rules (meta.json "rules"):
1. Trade two currency pairs, EUR_USD and USD_JPY. GBP_USD is left out because
   the authors find that sterling against the dollar is not a carry-trade pair.
2. On each rebalance date, read each pair's annual interest-rate difference
   (base currency rate minus quote currency rate) known on that date; it stands
   in for the forward premium. If the base currency pays more, go long the pair;
   if it pays less, go short the pair; if the two rates are equal, hold nothing
   in that pair. In every case the position is long the higher-rate currency and
   short the lower-rate one.
3. Decide once a month, on the last session of the month (our choice of day),
   matching the paper's one-month horizon, and hold the positions until the next
   month-end decision.
4. Give each pair a notional of 50% of NAV, long or short, for a gross exposure
   of at most 100% (our choice). Apply no volatility scaling, stop-loss or trend
   filter.

Implementation notes
* ctx.carry[pair] is r(base) - r(quote), so a positive value means long the pair
  (+0.5) and a negative value means short it (-0.5).
* A pair whose rate difference is missing (or not finite) gets weight 0; its
  share is not moved to the other pair.
* Each month-end decision sets the positions back to 50% notional, including
  those whose direction has not changed.
* The engine's one forced initial decision, before reporting starts, is not a
  month-end; the same rule is applied there.
* Prices are not used by the signal, so lookback is 1.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

NOTIONAL = 0.5


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "USD_JPY"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        targets: dict[str, float] = {}
        for pair in self.universe:
            diff = ctx.carry.get(pair)
            if diff is None or not math.isfinite(diff) or diff == 0.0:
                targets[pair] = 0.0
            else:
                targets[pair] = NOTIONAL if diff > 0.0 else -NOTIONAL
        return targets
