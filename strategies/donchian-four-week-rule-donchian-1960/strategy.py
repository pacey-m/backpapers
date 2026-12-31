"""Donchian's Four-Week Rule.

Source: Richard D. Donchian (1960), "Commodity Trend Timing (newsletter), the four-week rule".

Rules (meta.json "rules"):
1. The system runs separately on sixteen futures: S&P 500, Nasdaq-100, 10- and 30-year
   Treasuries, crude oil, natural gas, gold, silver, copper, corn, soybeans, wheat, euro, yen,
   pound and Australian dollar.
2. Go long when the close is above the highest of the previous 20 closes, and short when it is
   below the lowest of them. Keep that side until the opposite signal, so every market is always
   long or short.
3. Positions are sized to equal risk: 40% annual volatility divided by the number of markets,
   over each market's volatility of the last 60 sessions, with total exposure scaled down to
   190% if it is higher.
4. All positions are resized when any market changes side and on the last session of each week.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

DAYS = 20
VOL_DAYS = 60
MARKET_VOL = 0.40
MAX_GROSS = 1.9


def side(c: np.ndarray) -> float:
    """Always in the market: the direction of the latest close beyond the previous 20 closes."""
    for i in range(len(c) - 1, DAYS - 1, -1):
        past = c[i - DAYS: i]
        if c[i] > past.max():
            return 1.0
        if c[i] < past.min():
            return -1.0
    return 0.0


class Strategy(BaseStrategy):
    universe = ['ES=F', 'NQ=F', 'ZN=F', 'ZB=F', 'CL=F', 'NG=F', 'GC=F', 'SI=F', 'HG=F', 'ZC=F', 'ZS=F', 'ZW=F', '6E=F', '6J=F', '6B=F', '6A=F']
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        sides = {t: side(prices[t].to_numpy()) for t in self.universe}
        changed = any(s != np.sign(ctx.holdings.get(t, 0.0)) for t, s in sides.items())
        if not changed and not ctx.is_week_end:
            return None
        vol = prices.pct_change().iloc[-VOL_DAYS:].std() * 252 ** 0.5
        w = {t: s * MARKET_VOL / len(self.universe) / max(float(vol[t]), 0.01) for t, s in sides.items()}
        gross = sum(abs(x) for x in w.values())
        return {t: x * min(1.0, MAX_GROSS / gross) if gross else 0.0 for t, x in w.items()}
