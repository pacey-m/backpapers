"""Cross-sectional currency momentum on currency futures.

Paper: Menkhoff, L., Sarno, L., Schmeling, M. and Schrimpf, A. (2012), "Currency
Momentum Strategies", Journal of Financial Economics 106(3), 660-684.
doi:10.1016/j.jfineco.2012.06.009

Rules (meta.json "rules"):
1. At each month-end, compute each currency future's return over the past 21
   sessions (about one month; continuous front contracts, so the interest-rate
   difference earned through the futures basis is included, like the paper's
   forward-based excess returns).
2. Rank the eight currencies. Go long the top quarter (2) and short the bottom
   quarter (2), equally weighted: +50% each long, -50% each short, so the long side
   is +100% and the short side -100% of NAV.
3. Margin is idle cash, which earns nothing.

lookback = 30 sessions: 22 prices for the 21-session return.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION = 21
N_SIDE = 2
MARKETS = ["6E", "6J", "6B", "6A", "6C", "6S", "6M", "6N"]


class Strategy(BaseStrategy):
    universe = [f"{m}=F" for m in MARKETS]
    rebalance = "M"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        past = (prices.iloc[-1] / prices.iloc[-1 - FORMATION] - 1.0).dropna()
        out = {t: 0.0 for t in self.universe}
        if len(past) < 2 * N_SIDE:
            return out
        ranked = past.sort_values()
        for t in ranked.index[-N_SIDE:]:
            out[t] = 1.0 / N_SIDE
        for t in ranked.index[:N_SIDE]:
            out[t] = -1.0 / N_SIDE
        return out
