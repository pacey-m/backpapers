"""Commodity maturity spread: long third-contract, short front-contract futures.

Paper: Rallis, G., Miffre, J. and Fuertes, A.-M. (2013), "Strategic and Tactical
Roles of Enhanced Commodity Indices", Journal of Futures Markets 33(10),
965-992. doi:10.1002/fut.21571

Rules (meta.json "rules"):
1. The universe is 17 commodity markets: CL, BZ, NG, RB, HO, GC, SI, HG, PL, ZC,
   ZS, ZW, KE, ZL, LE, HE and GF. Each market has a front-contract series (for
   example CL=F) and a third-contract series (for example CL3=F).
2. Decide on the last session of each month.
3. A market is eligible if both its front series and its third series have a
   closing price on the decision date. Let N be the number of eligible markets.
4. For each eligible market, set the weight of the third contract to +1/N and
   the weight of the front contract to -1/N. Total long notional is 100% of NAV
   and total short notional is 100% of NAV (gross exposure 2).
5. Ineligible markets get zero weight on both series. There is no ranking,
   timing signal or volatility scaling: every eligible spread is held at all
   times.
6. Hold the weights until the next month-end decision.

Implementation notes
* Each leg is (1 - 1e-9)/N rather than exactly 1/N, so that floating-point
  rounding cannot push gross exposure above the limit of 2.
* The full target is returned at every decision, with zeros for ineligible
  series. If no market is eligible, every weight is zero.
* The engine's one forced initial decision is not necessarily a month-end; the
  same rule is applied there, so the portfolio is invested from the start.
* The rules use no price history, only whether a close exists on the decision
  date, so lookback = 1.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MARKETS = [
    "CL", "BZ", "NG", "RB", "HO",
    "GC", "SI", "HG", "PL",
    "ZC", "ZS", "ZW", "KE", "ZL",
    "LE", "HE", "GF",
]
# (front series, third series) for each market
PAIRS = [(f"{m}=F", f"{m}3=F") for m in MARKETS]
LEG_NOTIONAL = 1.0 - 1e-9


class Strategy(BaseStrategy):
    universe = [f"{m}{suffix}" for m in MARKETS for suffix in ("=F", "3=F")]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        eligible = [
            (front, third)
            for front, third in PAIRS
            if pd.notna(close.get(front)) and pd.notna(close.get(third))
        ]

        target = {ticker: 0.0 for ticker in self.universe}
        if not eligible:
            return target

        leg = LEG_NOTIONAL / len(eligible)
        for front, third in eligible:
            target[third] = leg
            target[front] = -leg
        return target
