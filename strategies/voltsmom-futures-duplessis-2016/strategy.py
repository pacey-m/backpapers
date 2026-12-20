"""Volatility-weighted time-series momentum on futures.

Paper: du Plessis, J. and Hallerbach, W. G. (2016), "Volatility Weighting
Applied to Momentum Strategies", The Journal of Alternative Investments 19(3),
40-58. doi:10.3905/jai.2017.19.3.040

Rules (meta.json "rules"):
1. At each month-end decision date, for each of the 14 futures compute the
   12-month return as the product of daily returns over the last 252 sessions,
   using back-adjusted price ratios.
2. Signal s_i = +1 if the 12-month return is positive, -1 if negative, 0 if
   there is not enough history.
3. Compute each market's own volatility as the standard deviation of the last
   60 daily returns, annualised by multiplying by sqrt(252).
4. Per-market position at a 10% annual risk target: raw_i = s_i * 0.10 / sigma_i.
5. Portfolio weight w_i = raw_i / N, where N is the number of markets with a
   valid signal (equal risk budget across markets).
6. If the sum of absolute weights exceeds 2, scale all weights down
   proportionally so it equals 2.
7. Hold the weights until the next month-end. Any capital not used stays in
   cash earning nothing. The strategy is long and short futures and is never
   fully invested in a single market.

Implementation notes
* The product of the last 252 daily returns equals the ratio of the latest
  back-adjusted price to the price 252 sessions earlier, so 253 non-missing
  rows are needed. Only returns and ratios are used, never price levels.
* A market is valid (and counts in N) when it has 253 non-missing prices at
  the end of the window and a finite, positive 60-day volatility; other markets
  get weight 0 and are not counted. A 12-month return of exactly zero gives
  s_i = 0 for a valid market (it still counts in N); this is the simplest
  reading of rule 2 and practically never happens.
* Volatility is the sample standard deviation (ddof=1, the pandas default).
* The engine's one forced initial decision (two sessions before OOS_START) is
  not a month-end; the rules are applied there the same way.
* lookback = 300 sessions comfortably holds the 253 prices needed.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_SESSIONS = 252
VOL_SESSIONS = 60
ANNUALISE = 252.0
TARGET_VOL = 0.10
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "ZN=F", "ZB=F", "ZF=F", "CL=F", "NG=F",
        "GC=F", "HG=F", "ZC=F", "ZS=F", "6E=F", "6J=F", "6B=F",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        raw: dict[str, float] = {}
        for t in self.universe:
            if t not in prices.columns:
                continue
            series = prices[t].iloc[-(MOM_SESSIONS + 1):]
            if len(series) < MOM_SESSIONS + 1 or series.isna().any():
                continue
            first, last = float(series.iloc[0]), float(series.iloc[-1])
            if not (first > 0.0 and np.isfinite(last)):
                continue
            mom = last / first - 1.0
            rets = series.pct_change().iloc[-VOL_SESSIONS:]
            sigma = float(rets.std()) * math.sqrt(ANNUALISE)
            if not np.isfinite(sigma) or sigma <= 0.0 or not np.isfinite(mom):
                continue
            signal = 1.0 if mom > 0.0 else (-1.0 if mom < 0.0 else 0.0)
            raw[t] = signal * TARGET_VOL / sigma

        n = len(raw)
        if n == 0:
            return {}
        w = {t: r / n for t, r in raw.items()}
        gross = sum(abs(v) for v in w.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross
            w = {t: v * scale for t, v in w.items()}
        return {t: float(v) for t, v in w.items()}
