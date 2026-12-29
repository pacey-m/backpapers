"""Cross-market futures carry on 22 CME markets.

Paper: Elangovan, S. (2026), "Predictable but Not Tradeable: A Pre-Registered
Test of Retail Trading Strategies on US Stocks, Futures and Options, 2016-2026",
Zenodo. doi:10.5281/zenodo.25451118

Rules (meta.json "rules"):
1. Trade 22 futures markets, using the front contract of each: ES, NQ, RTY, ZF,
   ZN, ZB, CL, NG, HO, RB, GC, SI, HG, ZC, ZS, ZW, 6E, 6J, 6B, 6A, 6C and 6S
   (our choice of the 22 markets).
2. Decide on the last session of each month (our choice); trades execute at the
   next session's close.
3. The carry signal of each market is its annualised roll yield on the decision
   date, front contract against next contract, positive in backwardation (our
   choice of measure and no smoothing).
4. Rank all markets that have a roll yield and a current price by this signal in
   one cross-sectional ranking. With N such markets and n = floor(N/3), go long
   the n highest and short the n lowest (our choice); n is 7 when all 22 are
   available.
5. Give each long a notional weight of +1/n and each short -1/n of NAV, so gross
   exposure is 2 and net exposure is 0; all other markets get zero weight. No
   volatility scaling, trend filter or stop (our choice). Hold until the next
   month-end.

Implementation notes
* The roll yield is the engine's ctx.carry. A market with no (or a non-finite)
  roll yield, or no price on the decision date, is left out of the ranking.
* The ranking runs from highest to lowest roll yield, with ties broken by ticker.
  Longs come from the top and shorts from the bottom, so they never overlap.
* If n = 0, nothing is held.
* Weights are multiplied by 0.999999 so that floating-point rounding cannot push
  gross exposure above the limit of 2.
* The engine's one forced initial decision is not a month-end; the same rules
  are applied to the data on that date.
* Only the latest price is needed, so the lookback is short.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MARKETS = [
    "ES=F", "NQ=F", "RTY=F",
    "ZF=F", "ZN=F", "ZB=F",
    "CL=F", "NG=F", "HO=F", "RB=F",
    "GC=F", "SI=F", "HG=F",
    "ZC=F", "ZS=F", "ZW=F",
    "6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F",
]
BUCKET_DIVISOR = 3
SIDE_GROSS = 1.0
ROUNDING_HAIRCUT = 0.999999


class Strategy(BaseStrategy):
    universe = list(MARKETS)
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        last = prices.iloc[-1]
        signal: dict[str, float] = {}
        for ticker in self.universe:
            roll_yield = ctx.carry.get(ticker)
            if roll_yield is None or not math.isfinite(roll_yield):
                continue
            if ticker not in last.index or not math.isfinite(last[ticker]):
                continue
            signal[ticker] = float(roll_yield)

        target = {ticker: 0.0 for ticker in self.universe}
        n = len(signal) // BUCKET_DIVISOR
        if n == 0:
            return target

        ranked = sorted(signal, key=lambda ticker: (-signal[ticker], ticker))
        size = SIDE_GROSS / n * ROUNDING_HAIRCUT
        for ticker in ranked[:n]:
            target[ticker] = size
        for ticker in ranked[-n:]:
            target[ticker] = -size
        return target
