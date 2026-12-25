"""Commodity futures basis carry (premium-sign rule).

Paper: Fama, E. F. (1984), "Forward and spot exchange rates", Journal of
Monetary Economics 14(3), 319-338. doi:10.1016/0304-3932(84)90046-1
(The paper studies currencies; applying its premium-sign idea to commodity
futures is an extension, see meta.json "deviations".)

Rules (meta.json "rules"):
1. The universe is 19 commodity futures: CL=F, NG=F, RB=F, HO=F, GC=F, SI=F,
   HG=F, PL=F, ZC=F, ZS=F, ZW=F, ZM=F, ZL=F, LE=F, HE=F, KT=F, YO=F, CJ=F,
   TT=F.
2. Decide on the last session of each month.
3. For each future, read its annualised roll yield on the decision date (front
   contract against the next contract; positive means backwardation). Use the
   value as given, with no smoothing or seasonal adjustment.
4. If the roll yield is positive, the future's position is long. If it is
   negative, the position is short. If it is exactly zero or not available, the
   future gets zero weight.
5. Let N be the number of futures with a long or short position. Each of them
   gets an absolute weight of 1/N of NAV, so gross exposure is 100%. If N is
   zero, hold nothing.
6. Net exposure is not neutralised: it follows the balance of backwardated and
   contango markets. There is no volatility scaling, ranking or stop-loss.
7. Hold the weights until the next month-end decision.

Implementation notes
* The roll yield is ``ctx.carry[ticker]``. A missing or non-finite value counts
  as not available and is excluded from N. ``prices`` is not used: the signal
  is never derived from back-adjusted price levels.
* Every decision returns a weight for all 19 futures, with zeros for the
  excluded ones, so each month-end resets the whole portfolio.
* The engine's one forced initial decision is not a month-end; the same rule is
  applied there to the roll yields known on that date.
* lookback is minimal because no price history is needed.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

FUTURES = [
    "CL=F", "NG=F", "RB=F", "HO=F",
    "GC=F", "SI=F", "HG=F", "PL=F",
    "ZC=F", "ZS=F", "ZW=F", "ZM=F", "ZL=F",
    "LE=F", "HE=F",
    "KT=F", "YO=F", "CJ=F", "TT=F",
]
GROSS_EXPOSURE = 1.0


class Strategy(BaseStrategy):
    universe = list(FUTURES)
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        signs: dict[str, float] = {}
        for ticker in self.universe:
            roll_yield = ctx.carry.get(ticker)
            if roll_yield is None or not math.isfinite(roll_yield) or roll_yield == 0.0:
                continue
            signs[ticker] = 1.0 if roll_yield > 0.0 else -1.0

        target = {ticker: 0.0 for ticker in self.universe}
        if not signs:
            return target

        size = GROSS_EXPOSURE / len(signs)
        for ticker, sign in signs.items():
            target[ticker] = sign * size
        return target
