"""Commodity futures carry (cross-sectional, rank-weighted).

Paper: Koijen, R. S. J., Moskowitz, T. J., Pedersen, L. H. and Vrugt, E. B.
(2018), "Carry", Journal of Financial Economics 127(2), 197-225.
doi:10.1016/j.jfineco.2017.11.002

Rules (meta.json "rules"):
1. At each month-end, read every commodity's carry: the annualised roll yield of
   the front contract against the next listed month, ctx.carry (positive =
   backwardation, which a long position earns as the contract converges).
2. Rank the commodities by carry. Weight each by its rank minus the average
   rank, then scale so the long side sums to +100% and the short side to -100%
   of NAV (the paper's rank-weighted carry portfolio): long high-carry, short
   low-carry commodities.
3. A commodity without a carry value that month gets no position.
4. Margin is idle cash, which earns nothing.

lookback = 5: the signal is the current carry only.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MARKETS = ["CL", "NG", "RB", "HO",                    # energy
           "GC", "SI", "HG", "PL", "PA",              # metals
           "ZC", "ZS", "ZW", "KE", "ZM", "ZL",        # grains and oilseeds
           "LE", "HE", "GF"]                          # livestock


class Strategy(BaseStrategy):
    universe = [f"{m}=F" for m in MARKETS]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        carry = pd.Series({t: ctx.carry[t] for t in self.universe
                           if t in ctx.carry and pd.notna(ctx.carry[t]) and pd.notna(prices[t].iloc[-1])})
        out = {t: 0.0 for t in self.universe}
        if len(carry) < 2:
            return out
        rank = carry.rank(method="average")
        z = rank - rank.mean()
        longs, shorts = z[z > 0].sum(), -z[z < 0].sum()
        if longs <= 0 or shorts <= 0:
            return out
        for t, v in z.items():
            out[t] = float(v / longs) if v > 0 else float(v / shorts) if v < 0 else 0.0
        return out
