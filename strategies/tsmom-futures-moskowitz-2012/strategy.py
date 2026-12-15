"""Time-series momentum on futures.

Paper: Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012), "Time Series
Momentum", Journal of Financial Economics 104(2), 228-250.
doi:10.1016/j.jfineco.2011.11.003

The paper's own instruments: futures. This is the futures version of
tsmom-moskowitz-2012 (which uses eight ETFs as stand-ins), on 28 liquid CME
markets across equity indices, Treasuries, energy, metals, grains, livestock
and currencies (continuous front contracts, open-interest rolls).

Rules (meta.json "rules"):
1. At each month-end, compute every market's return over the past 252 sessions
   (back-adjusted continuous front contract, so rolls are included).
2. Long the market if that return is positive, short it if negative (0 if exactly 0).
3. Size each position to a 40% annualised volatility target divided by the
   number of markets (28): |w| = (0.40 / 28) / sigma, with sigma the
   exponentially weighted standard deviation of daily returns with a 60-session
   centre of mass (pandas ewm(com=60)), annualised by sqrt(252).
4. If gross notional exposure (sum |w|) exceeds 200% of NAV, scale all positions
   down proportionally to 200%.
5. Margin not used by positions is idle cash, which earns nothing.

lookback = 300 sessions: 253 prices for the 252-session return, and the rest
gives the volatility estimate a longer history.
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

MARKETS = ["ES", "NQ", "YM",                      # equity indices
           "ZT", "ZF", "ZN", "ZB",                # Treasuries
           "CL", "NG", "RB", "HO",                # energy
           "GC", "SI", "HG", "PL",                # metals
           "ZC", "ZS", "ZW", "ZM", "ZL",          # grains
           "LE", "HE",                            # livestock
           "6E", "6J", "6B", "6A", "6C", "6S"]    # currencies


class Strategy(BaseStrategy):
    universe = [f"{m}=F" for m in MARKETS]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        past_return = prices.iloc[-1] / prices.iloc[-1 - MOM_SESSIONS] - 1.0
        daily = prices.pct_change(fill_method=None).iloc[1:]
        sigma = daily.ewm(com=VOL_COM).std().iloc[-1] * math.sqrt(252)
        per_market = TARGET_VOL / len(self.universe)
        w = (np.sign(past_return) * per_market / sigma).replace([np.inf, -np.inf], np.nan).fillna(0.0)
        gross = float(w.abs().sum())
        if gross > MAX_GROSS:
            w = w * (MAX_GROSS / gross)
        return {t: float(w[t]) for t in self.universe}
