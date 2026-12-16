"""Cross-sectional commodity futures momentum (long-short quintiles).

Paper: Miffre, J. and Rallis, G. (2007), "Momentum Strategies in Commodity
Futures Markets", Journal of Banking & Finance 31(6), 1863-1886.
doi:10.1016/j.jbankfin.2006.12.005

Rules (meta.json "rules"):
1. At each month-end, compute each commodity's return over the past 252 sessions
   (back-adjusted continuous front contract, so roll returns are included).
2. Rank the commodities. Go long the top fifth (winners) and short the bottom
   fifth (losers), equally weighted: the long side is +100% and the short side
   -100% of NAV. Hold for one month.
3. Margin is idle cash, which earns nothing.

lookback = 260 sessions: 253 prices for the 252-session return.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION = 252
MARKETS = ["CL", "NG", "RB", "HO",                    # energy
           "GC", "SI", "HG", "PL", "PA",              # metals
           "ZC", "ZS", "ZW", "KE", "ZM", "ZL",        # grains and oilseeds
           "LE", "HE", "GF"]                          # livestock


class Strategy(BaseStrategy):
    universe = [f"{m}=F" for m in MARKETS]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        past = (prices.iloc[-1] / prices.iloc[-1 - FORMATION] - 1.0).dropna()
        out = {t: 0.0 for t in self.universe}
        n = len(past) // 5
        if n < 1:
            return out
        ranked = past.sort_values()
        for t in ranked.index[-n:]:
            out[t] = 1.0 / n
        for t in ranked.index[:n]:
            out[t] = -1.0 / n
        return out
