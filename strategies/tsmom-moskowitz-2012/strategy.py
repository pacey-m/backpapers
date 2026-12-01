"""Time-series momentum.

Paper: Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012), "Time Series
Momentum", Journal of Financial Economics 104(2), 228-250.
doi:10.1016/j.jfineco.2011.11.003

Rules (meta.json "rules"):
1. At each month-end, compute every ETF's total return over the past 252 sessions.
2. Long the ETF if that return is positive, short it if negative (0 if exactly 0).
3. Size each position to a 40% annualised volatility target divided by the number
   of ETFs (8): |w| = (0.40 / 8) / sigma, where sigma is the exponentially weighted
   standard deviation of daily returns with a 60-session centre of mass
   (pandas ewm(com=60)), annualised by sqrt(252).
4. If gross exposure (sum |w|) exceeds 200% of NAV, scale all positions down
   proportionally to 200%.
5. Capital not used by positions earns the T-bill rate (handled by the engine).

lookback = 300 sessions: 253 prices for the 252-session return, and the rest
gives the EWMA volatility a longer history.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TARGET_VOL = 0.40
MOM_SESSIONS = 252
VOL_COM = 60
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = ["SPY", "EFA", "EEM", "IEF", "TLT", "GLD", "DBC", "UUP"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        past_return = prices.iloc[-1] / prices.iloc[-1 - MOM_SESSIONS] - 1.0
        daily = prices.pct_change().iloc[1:]
        sigma = daily.ewm(com=VOL_COM).std().iloc[-1] * math.sqrt(252)
        per_asset = TARGET_VOL / len(self.universe)
        w = np.sign(past_return) * per_asset / sigma
        gross = float(w.abs().sum())
        if gross > MAX_GROSS:
            w = w * (MAX_GROSS / gross)
        return {t: float(w[t]) for t in self.universe}
