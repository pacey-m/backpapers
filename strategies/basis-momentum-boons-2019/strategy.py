"""Commodity basis-momentum (long-short terciles).

Paper: Boons, M. and Prado, M. P. (2019), "Basis-Momentum", Journal of Finance
74(1), 239-279. doi:10.1111/jofi.12738

Rules (meta.json "rules"):
1. At each month-end, for every commodity compute basis-momentum: the 252-session
   return of the first-nearby contract (X=F) minus the 252-session return of the
   second-nearby contract (X2=F), both as continuous back-adjusted series.
2. Sort the commodities on basis-momentum. Go long the top third and short the
   bottom third, equally weighted: the long side sums to +100% and the short side
   to -100% of NAV.
3. Only the first-nearby contracts are traded; the second-nearby series are read
   for the signal only (weight 0).
4. Margin is idle cash, which earns nothing.

lookback = 260 sessions: 253 prices for the 252-session returns.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_SESSIONS = 252
MARKETS = ["CL", "NG", "RB", "HO",                    # energy
           "GC", "SI", "HG", "PL", "PA",              # metals
           "ZC", "ZS", "ZW", "KE", "ZM", "ZL",        # grains and oilseeds
           "LE", "HE", "GF"]                          # livestock


class Strategy(BaseStrategy):
    universe = [f"{m}=F" for m in MARKETS] + [f"{m}2=F" for m in MARKETS]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        past = prices.iloc[-1] / prices.iloc[-1 - MOM_SESSIONS] - 1.0
        bm = pd.Series({f"{m}=F": past[f"{m}=F"] - past[f"{m}2=F"] for m in MARKETS}).dropna()
        out = {t: 0.0 for t in self.universe}
        n = len(bm) // 3
        if n < 1:
            return out
        ranked = bm.sort_values()
        for t in ranked.index[-n:]:
            out[t] = 1.0 / n
        for t in ranked.index[:n]:
            out[t] = -1.0 / n
        return out
