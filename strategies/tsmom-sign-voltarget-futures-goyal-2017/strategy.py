"""Time-series momentum on multi-asset futures (volatility-scaled, sign of 12-month return).

Paper: Goyal, A. and Jegadeesh, N. (2017), "Cross-Sectional and Time-Series
Tests of Return Predictability: What Is the Difference?", Review of Financial
Studies. doi:10.1093/rfs/hhx131

Rules (meta.json "rules"):
1. Universe: the 20 futures listed in instruments, using back-adjusted
   front-contract prices. Compute all signals from returns, never from price
   levels.
2. At each month-end session, compute each market's trailing 12-month return as
   the compounded product of its last 252 daily returns, minus 1. Skip any
   market with fewer than 253 sessions of history.
3. Signal s_i = +1 if the 12-month return is above 0, otherwise -1.
4. Estimate each market's annualised volatility as the standard deviation of
   its last 60 daily returns times sqrt(252).
5. Raw weight w_i = s_i * 0.10 / vol_i, i.e. a 10% annualised volatility target
   per market. Cap each |w_i| at 0.5.
6. If the sum of |w_i| exceeds 2, scale all weights down proportionally so the
   gross exposure is exactly 2.
7. Weights are notional exposures as a fraction of NAV. No cash is needed, and
   the portfolio is always net long or short, never in cash.
8. Hold the weights until the next month-end rebalance.

Implementation notes
* Daily returns are pct_change of the back-adjusted series (each is a real
  return of the contract held). The 12-month return is prod(1 + r) - 1 over
  the last 252 daily returns.
* A market is skipped (weight 0) if any of its last 253 prices is missing, or
  if its 252 returns or its volatility are not finite, or its volatility is 0
  (a zero-volatility market cannot be sized; simplest reading: no position).
* The engine's one forced initial decision (not a month-end) uses the same
  computation on the latest close.
* Standard deviation uses pandas' default sample estimator (ddof=1).
* lookback = 300 sessions comfortably holds the 253 prices needed.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_WINDOW = 252
VOL_WINDOW = 60
TARGET_VOL = 0.10
MAX_ABS_WEIGHT = 0.5
MAX_GROSS = 2.0
ANNUALISE = 252


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "RTY=F", "ZN=F", "ZB=F", "ZF=F", "CL=F", "HO=F", "GC=F",
        "SI=F", "HG=F", "ZC=F", "ZS=F", "ZW=F", "LE=F", "ZM=F", "6E=F",
        "6J=F", "6B=F", "6A=F", "6C=F",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {t: 0.0 for t in self.universe}
        window = prices.iloc[-(MOM_WINDOW + 1):]
        if len(window) < MOM_WINDOW + 1:
            return out

        for t in self.universe:
            if t not in window.columns:
                continue
            px = window[t]
            if px.isna().any():
                continue
            rets = px.pct_change().iloc[1:]
            if len(rets) < MOM_WINDOW or not np.isfinite(rets.to_numpy()).all():
                continue
            mom = float((1.0 + rets).prod()) - 1.0
            vol = float(rets.iloc[-VOL_WINDOW:].std()) * math.sqrt(ANNUALISE)
            if not math.isfinite(mom) or not math.isfinite(vol) or vol <= 0.0:
                continue
            sign = 1.0 if mom > 0.0 else -1.0
            w = sign * TARGET_VOL / vol
            out[t] = float(max(-MAX_ABS_WEIGHT, min(MAX_ABS_WEIGHT, w)))

        gross = sum(abs(w) for w in out.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross
            out = {t: float(w * scale) for t, w in out.items()}
        return out
