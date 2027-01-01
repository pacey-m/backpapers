"""Commodity futures carry: long above-median roll yield, short below.

Paper: Daniel, K., Hodrick, R. J. and Lu, Z. (2017), "The Carry Trade: Risks and
Drawdowns", Critical Finance Review. doi:10.1561/104.00000051
(The paper tests the rule on G10 currencies only; applying it to commodity
futures is an extension, see meta.json "replication".)

Rules (meta.json "rules"):
1. Universe: the 23 commodity futures listed in instruments, front contract.
   Every market with an available roll yield on the decision date is included.
2. The carry of each market is its annualised roll yield (front contract against
   the next one) on the decision date; positive means backwardation, the futures
   counterpart of a forward discount. It takes the place of the currency's
   interest rate, so a higher value means higher carry.
3. On the last session of each month, compute the median of the carry values
   across all included markets.
4. Go long every market whose carry is strictly above the median and short every
   market whose carry is strictly below it. A market exactly at the median gets
   zero weight.
5. Each long has weight +1/N and each short -1/N of NAV, where N is the number of
   included markets, including any at the median. Gross notional exposure is
   therefore at most 1. No volatility scaling, spread weighting, filters or stops.
6. Hold the positions for one month and rebalance to new equal weights at the
   next month-end.

Implementation notes
* The roll yield is ctx.carry, used as given (no smoothing or seasonal
  adjustment). Back-adjusted price levels never enter the signal.
* A market is dropped if its roll yield is missing or not finite, or if it has no
  price on the decision date. N and the median use the remaining markets only.
  Dropped markets get zero weight.
* With fewer than 2 included markets, every weight is zero.
* The engine's one forced initial decision is not a month-end; the same rule is
  applied to the roll yields of that date.
* Only the latest price row is needed (to check that a price exists), so
  lookback = 1.
* Futures contracts are large: holding each of up to 23 markets at about 1/N of
  NAV takes a capital of several million dollars or more.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_MARKETS = 2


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
        close = prices.iloc[-1]
        carry = {
            t: float(ctx.carry[t])
            for t in self.universe
            if t in ctx.carry
            and math.isfinite(ctx.carry[t])
            and math.isfinite(close[t])
        }

        target = {t: 0.0 for t in self.universe}
        count = len(carry)
        if count < MIN_MARKETS:
            return target

        median = float(np.median(list(carry.values())))
        slice_weight = 1.0 / count
        for ticker, value in carry.items():
            if value > median:
                target[ticker] = slice_weight
            elif value < median:
                target[ticker] = -slice_weight
        return target
