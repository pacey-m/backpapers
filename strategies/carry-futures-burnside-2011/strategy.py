"""Sign-based carry on commodity and Treasury futures.

Paper: Burnside, C., Eichenbaum, M., Kleshchelski, I. and Rebelo, S. (2011),
"Do Peso Problems Explain the Returns to the Carry Trade?", Review of Financial
Studies. doi:10.1093/rfs/hhq138
The paper studies currency forwards; applying its rule to futures is our
extension, not one of its results.

Rules (meta.json "rules"):
1. Universe (our choice of markets): the front contracts of CL, NG, RB, HO, GC,
   SI, HG, ZC, ZS, ZW, LE, HE, ZT, ZF, ZN and ZB futures.
2. Decide on the last session of each month. For each market, read the
   annualised roll yield of the front contract against the next one on that date
   (positive = backwardation, the counterpart of a forward discount; zero or
   negative = the counterpart of a forward premium).
3. Take a long position in each market with a roll yield above zero, and a short
   position in each market with a roll yield of zero or below. Only the sign
   matters, not the size.
4. Give every market the same absolute weight, 1/n of NAV, where n is the number
   of markets with an available roll yield on the decision date. Gross exposure
   is therefore 100%. There is no volatility scaling, filter or stop.
5. Hold the positions for one month, then recompute all signals and weights at
   the next month-end.

Implementation notes
* The roll yield is ctx.carry[ticker].
* A market counts towards n only if it has a finite roll yield and a finite
  price on the decision date. Other markets get weight 0.
* If no market qualifies, nothing is held.
* No price history is needed beyond the decision date, so lookback = 1.
* The engine's one forced initial decision, which is not a month-end, applies
  the same rule to the roll yields of that date.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MARKETS = [
    "CL=F", "NG=F", "RB=F", "HO=F",          # energy
    "GC=F", "SI=F", "HG=F",                  # metals
    "ZC=F", "ZS=F", "ZW=F",                  # grains
    "LE=F", "HE=F",                          # livestock
    "ZT=F", "ZF=F", "ZN=F", "ZB=F",          # US Treasuries
]


class Strategy(BaseStrategy):
    universe = MARKETS
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        roll_yields: dict[str, float] = {}
        for ticker in self.universe:
            roll_yield = ctx.carry.get(ticker)
            if roll_yield is None or not math.isfinite(roll_yield):
                continue
            if not math.isfinite(close[ticker]):
                continue
            roll_yields[ticker] = float(roll_yield)

        target = {ticker: 0.0 for ticker in self.universe}
        if not roll_yields:
            return target

        size = 1.0 / len(roll_yields)
        for ticker, roll_yield in roll_yields.items():
            target[ticker] = size if roll_yield > 0.0 else -size
        return target
