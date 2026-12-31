"""Trend Following over 1, 3 and 12 Months.

Source: Brian Hurst, Yao Hua Ooi, Lasse Heje Pedersen (2017), "A Century of Evidence on Trend-
Following Investing".

Rules (meta.json "rules"):
1. The system runs separately on sixteen futures: S&P 500, Nasdaq-100, 10- and 30-year
   Treasuries, crude oil, natural gas, gold, silver, copper, corn, soybeans, wheat, euro, yen,
   pound and Australian dollar.
2. On the last session of each month, take the sign of each market's return over the last 21, 63
   and 252 sessions, and average the three.
3. Multiply by 40% annual volatility divided by 16, over the market's volatility of the last 60
   sessions. Scale total exposure down to 190% if it is higher.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HORIZONS = (21, 63, 252)
VOL_DAYS = 60
MARKET_VOL = 0.40
MAX_GROSS = 1.9


class Strategy(BaseStrategy):
    universe = ['ES=F', 'NQ=F', 'ZN=F', 'ZB=F', 'CL=F', 'NG=F', 'GC=F', 'SI=F', 'HG=F', 'ZC=F', 'ZS=F', 'ZW=F', '6E=F', '6J=F', '6B=F', '6A=F']
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        last = prices.iloc[-1]
        score = sum(np.sign(last / prices.iloc[-1 - h] - 1) for h in HORIZONS) / len(HORIZONS)
        vol = prices.pct_change().iloc[-VOL_DAYS:].std() * 252 ** 0.5
        w = score * MARKET_VOL / len(self.universe) / vol.clip(lower=0.01)
        gross = float(w.abs().sum())
        w = w * min(1.0, MAX_GROSS / gross) if gross else w
        return {t: float(w[t]) for t in self.universe}
