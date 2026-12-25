"""Commodity futures curve carry (long-short).

Paper: Boal, F. and Wiederhold, J. (2021), "Rethinking Commodities", The Journal
of Alternative Investments. doi:10.3905/jai.2021.1.132

Rules (meta.json "rules"):
1. Universe: the 23 commodity futures listed in the instruments, each traded
   through its front contract.
2. On the last session of each month, read each market's annualised roll yield
   (front contract against next contract; positive means backwardation) as of
   that date. No smoothing or seasonal adjustment is applied.
3. A market is eligible if it has a finite roll yield and a price on the
   decision date. Let N be the number of eligible markets. If N is below 6,
   hold no positions.
4. Rank the eligible markets by roll yield, highest first, and set
   k = floor(N / 3).
5. Go long the k markets with the highest roll yield, each with weight
   +0.5 / k of NAV.
6. Go short the k markets with the lowest roll yield, each with weight
   -0.5 / k of NAV.
7. All other markets have zero weight. Gross notional exposure is 100% of NAV
   and net exposure is zero.
8. Hold the weights until the next month-end decision.

Implementation notes
* The roll yield is ctx.carry[ticker]. A market missing from ctx.carry, or with
  a non-finite value, is not eligible.
* Ties: there is one ranking, by roll yield (highest first) and then by ticker in
  alphabetical order. Longs are its first k names and shorts its last k.
* The engine's one forced initial decision is not a month-end; the same rule is
  applied to the data of that date.
* No history is needed beyond the decision date's price; lookback is kept small.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_ELIGIBLE = 6
SIDE_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        roll_yield: dict[str, float] = {}
        for ticker in self.universe:
            value = ctx.carry.get(ticker)
            if value is None or not math.isfinite(value):
                continue
            if ticker not in close.index or not math.isfinite(close[ticker]):
                continue
            roll_yield[ticker] = float(value)

        eligible = len(roll_yield)
        if eligible < MIN_ELIGIBLE:
            return {}

        ranked = sorted(roll_yield, key=lambda t: (-roll_yield[t], t))
        k = eligible // 3
        weight = SIDE_GROSS / k

        target = {ticker: weight for ticker in ranked[:k]}
        target.update({ticker: -weight for ticker in ranked[-k:]})
        return target
