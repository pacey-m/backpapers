"""Kaufman's Adaptive Moving Average.

Source: Perry J. Kaufman (1995), "Smarter Trading: Improving Performance in Changing Markets".

Rules (meta.json "rules"):
1. The system runs separately on sixteen futures: S&P 500, Nasdaq-100, 10- and 30-year
   Treasuries, crude oil, natural gas, gold, silver, copper, corn, soybeans, wheat, euro, yen,
   pound and Australian dollar.
2. The efficiency ratio is the net change over 10 days divided by the sum of the daily changes.
   It sets the average's speed between that of a 2-day and a 30-day exponential average.
3. Go long when the average has risen from its last low by more than 0.1 standard deviations of
   its own daily changes (20 days), and short when it has fallen that far from its last high.
4. Positions are sized to equal risk: 40% annual volatility divided by the number of markets,
   over each market's volatility of the last 60 sessions, with total exposure scaled down to
   190% if it is higher.
5. All positions are resized when any market changes side and on the last session of each week.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ER_DAYS, FAST, SLOW = 10, 2, 30
FILTER, FILTER_DAYS = 0.1, 20
VOL_DAYS = 60
MARKET_VOL = 0.40
MAX_GROSS = 1.9


def side(c: np.ndarray) -> float:
    """Direction of Kaufman's adaptive average, turning once it moves a filter away from its last extreme."""
    fast, slow = 2 / (FAST + 1), 2 / (SLOW + 1)
    steps = np.abs(np.diff(c, prepend=c[0]))
    k = c.copy()
    for i in range(ER_DAYS, len(c)):
        path = steps[i - ER_DAYS + 1: i + 1].sum()
        er = abs(c[i] - c[i - ER_DAYS]) / path if path > 0 else 0.0
        k[i] = k[i - 1] + (er * (fast - slow) + slow) ** 2 * (c[i] - k[i - 1])
    now, low, high = 0.0, k[ER_DAYS + FILTER_DAYS], k[ER_DAYS + FILTER_DAYS]
    for i in range(ER_DAYS + FILTER_DAYS + 1, len(c)):
        gap = FILTER * np.diff(k[i - FILTER_DAYS: i + 1]).std()
        low, high = min(low, k[i]), max(high, k[i])
        if now <= 0 and k[i] - low > gap:
            now, high = 1.0, k[i]
        elif now >= 0 and high - k[i] > gap:
            now, low = -1.0, k[i]
    return now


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
