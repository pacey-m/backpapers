"""Scaled cross-sectional momentum across futures asset classes.

Paper: Goyal, A. and Jegadeesh, N. (2017), "Cross-Sectional and Time-Series
Tests of Return Predictability: What Is the Difference?", Review of Financial
Studies. doi:10.1093/rfs/hhx131

Rules (meta.json "rules"):
1. Universe: the 21 listed futures. At each month-end decision date, compute
   each market's total return over the past 252 sessions (adjusted futures
   prices, ratio of the current close to the close 252 sessions earlier
   minus 1).
2. Compute each market's annualised volatility from daily returns over the
   past 60 sessions; skip a market with missing data.
3. Cross-sectional score = market's 12-month return minus the cross-sectional
   mean of the 12-month returns across all markets with data.
4. Raw weight_i = score_i divided by vol_i (scaling by volatility, as in the
   paper's scaled strategies). Subtract the mean of the raw weights to enforce
   exactly zero net exposure.
5. Rescale all weights so the sum of absolute weights equals 1.5 (long about
   0.75 and short about 0.75).
6. Hold the weights until the next month-end. The portfolio is always long
   and short.

Implementation notes
* Only returns and ratios of the back-adjusted prices are used, never levels.
* A market "has data" when its last 253 closes (252 returns) are all priced
  and its 60-session volatility is positive and finite; markets without data
  are left out of every step (the mean in rule 3, the demeaning in rule 4 and
  the rescaling in rule 5) and get weight 0.
* Volatility = sample standard deviation of the last 60 daily returns times
  sqrt(252).
* If fewer than 4 markets have data, or the demeaned weights are all zero, no
  positions are held.
* The engine's forced first decision (not a month-end) uses the latest close.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_SESSIONS = 252
VOL_SESSIONS = 60
ANNUALISE = 252.0
GROSS = 1.5
MIN_MARKETS = 4


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "RTY=F", "YM=F",
        "ZT=F", "ZF=F", "ZN=F", "ZB=F",
        "CL=F", "GC=F", "SI=F", "HG=F",
        "ZC=F", "ZS=F", "ZW=F",
        "6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < MOM_SESSIONS + 1:
            return {}
        window = prices.iloc[-(MOM_SESSIONS + 1):]
        rets: dict[str, float] = {}
        vols: dict[str, float] = {}
        for t in self.universe:
            if t not in window.columns:
                continue
            p = window[t]
            if p.isna().any() or (p <= 0).any():
                continue
            r12 = float(p.iloc[-1] / p.iloc[0] - 1.0)
            daily = p.pct_change().iloc[-VOL_SESSIONS:]
            vol = float(daily.std(ddof=1)) * math.sqrt(ANNUALISE)
            if not (math.isfinite(r12) and math.isfinite(vol)) or vol <= 0.0:
                continue
            rets[t] = r12
            vols[t] = vol

        if len(rets) < MIN_MARKETS:
            return {}

        r = pd.Series(rets)
        v = pd.Series(vols)
        score = r - r.mean()
        raw = score / v
        raw = raw - raw.mean()
        gross = float(raw.abs().sum())
        if not math.isfinite(gross) or gross <= 0.0:
            return {}
        w = raw * (GROSS / gross)
        return {t: float(w[t]) for t in w.index if np.isfinite(w[t])}
