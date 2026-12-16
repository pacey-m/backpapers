"""Commodity skewness: long the most negatively skewed commodities, short the most positively skewed.

Paper: Fernandez-Perez, A., Frijns, B., Fuertes, A.-M. and Miffre, J. (2018),
"The skewness of commodity futures returns", Journal of Banking & Finance 86,
143-158.

Rules (meta.json "rules"):
1. At each month-end, compute for every commodity the skewness of its daily
   returns over the past 252 sessions (continuous front contract).
2. Go long the fifth of commodities with the lowest skewness and short the fifth
   with the highest, equally weighted: +50% of NAV long, -50% short.
3. Margin is idle cash, which earns nothing.

lookback = 260 sessions.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252
SIDE = 0.5
MARKETS = ["CL", "NG", "RB", "HO",                    # energy
           "GC", "SI", "HG", "PL", "PA",              # metals
           "ZC", "ZS", "ZW", "KE", "ZM", "ZL",        # grains and oilseeds
           "LE", "HE", "GF"]                          # livestock


class Strategy(BaseStrategy):
    universe = [f"{m}=F" for m in MARKETS]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        daily = prices.pct_change(fill_method=None).iloc[-WINDOW:]
        ok = daily.count() >= WINDOW * 0.9
        skew = daily.skew()[ok].dropna()
        out = {t: 0.0 for t in self.universe}
        n = len(skew) // 5
        if n < 1:
            return out
        ranked = skew.sort_values()
        for t in ranked.index[:n]:
            out[t] = SIDE / n
        for t in ranked.index[-n:]:
            out[t] = -SIDE / n
        return out
