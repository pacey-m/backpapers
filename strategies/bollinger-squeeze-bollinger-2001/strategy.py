"""Bollinger Band Squeeze.

Source: John Bollinger (2001), "Bollinger on Bollinger Bands".

Rules (meta.json "rules"):
1. The system runs separately on sixteen futures: S&P 500, Nasdaq-100, 10- and 30-year
   Treasuries, crude oil, natural gas, gold, silver, copper, corn, soybeans, wheat, euro, yen,
   pound and Australian dollar.
2. Bands are the 20-day average plus and minus two standard deviations. A squeeze is a band
   width at its lowest in 125 sessions, at some point in the last 10.
3. During a squeeze, go long on a close above the upper band and short on a close below the
   lower one.
4. Leave when the close crosses the 20-day average.
5. Positions are sized to equal risk: 40% annual volatility divided by the number of markets,
   over each market's volatility of the last 60 sessions, with total exposure scaled down to
   190% if it is higher.
6. All positions are resized when any market changes side and on the last session of each week.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

DAYS, WIDTH = 20, 2.0
SQUEEZE_DAYS, RECENT = 125, 10
VOL_DAYS = 60
MARKET_VOL = 0.40
MAX_GROSS = 1.9


def side(c: np.ndarray) -> float:
    """Follow a close outside the bands soon after a six-month low in band width; leave at the middle band."""
    s = pd.Series(c)
    mid, sd = s.rolling(DAYS).mean().to_numpy(), s.rolling(DAYS).std(ddof=0).to_numpy()
    width = pd.Series(2 * WIDTH * sd / mid)
    tight = (width <= width.rolling(SQUEEZE_DAYS).min()).rolling(RECENT).max().to_numpy() > 0
    now = 0.0
    for i in range(DAYS + SQUEEZE_DAYS + RECENT, len(c)):
        if now and (c[i] - mid[i]) * now < 0:
            now = 0.0
        if not now and tight[i]:
            now = 1.0 if c[i] > mid[i] + WIDTH * sd[i] else -1.0 if c[i] < mid[i] - WIDTH * sd[i] else 0.0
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
