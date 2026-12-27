"""Commodity futures carry: long backwardation, short contango.

Paper: Daniel, K., Hodrick, R. J. and Lu, Z. (2017), "The Carry Trade: Risks
and Drawdowns", Critical Finance Review. doi:10.1561/104.00000051
(The paper studies G10 currencies; applying the sort to commodity futures is an
extension, see meta.json "replication".)

Rules (meta.json "rules"):
1. Decide on the last session of each month. Trades execute at the next
   session's close.
2. For each of the 23 commodity futures, read the annualised roll yield of the
   front contract against the next contract on the decision date (positive =
   backwardation). No averaging or seasonal adjustment is applied.
3. A market is eligible if it has both a price and a finite roll yield on the
   decision date. Let N be the number of eligible markets and K = floor(N / 3).
4. If N is less than 6, set all weights to zero.
5. Rank the eligible markets by roll yield from highest to lowest, breaking ties
   by ticker in alphabetical order.
6. Go long the K markets with the highest roll yield, each with a weight of
   +1/K, so the long side totals +100% of NAV in notional.
7. Go short the K markets with the lowest roll yield, each with a weight of
   -1/K, so the short side totals -100% of NAV in notional.
8. The long and short sides are chosen by rank only, whatever the sign of the
   roll yield. All other markets have zero weight.
9. Weights are reset to these targets at every month-end. There is no volatility
   scaling, stop-loss or other filter.

Implementation notes
* The roll yield is ctx.carry[ticker]; it is never derived from the
  back-adjusted price levels. A ticker missing from ctx.carry is not eligible.
* "Has a price" means a finite value in the decision date's row of prices.
* The shorts are the last K markets of the single ranking in rule 5, so ties are
  resolved by that same ordering on both sides.
* Every ticker gets an explicit weight, so positions no longer selected are
  closed.
* The engine's one forced initial decision is not a month-end; the same rules
  are applied to the data of that date.
* No price history is needed, so lookback is 1 session.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_ELIGIBLE = 6
BUCKETS = 3
SIDE_NOTIONAL = 1.0


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        last = prices.iloc[-1]
        roll_yield: dict[str, float] = {}
        for ticker in self.universe:
            carry = ctx.carry.get(ticker)
            if carry is None or not math.isfinite(carry):
                continue
            if not math.isfinite(last[ticker]):
                continue
            roll_yield[ticker] = float(carry)

        target = {ticker: 0.0 for ticker in self.universe}
        eligible = len(roll_yield)
        if eligible < MIN_ELIGIBLE:
            return target

        count = eligible // BUCKETS
        ranked = sorted(roll_yield, key=lambda t: (-roll_yield[t], t))
        for ticker in ranked[:count]:
            target[ticker] = SIDE_NOTIONAL / count
        for ticker in ranked[-count:]:
            target[ticker] = -SIDE_NOTIONAL / count
        return target
