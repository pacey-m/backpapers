"""Multi-asset ETF TSMOM with 1/3/12-month blended signals and volatility targeting.

Paper: Lo Presti, F. (2026), "Mean Reversion Meets Trend: A Two-Strategy
Portfolio with Crisis Protection", SSRN. doi:10.2139/ssrn.7816561

Rules (meta.json "rules"):
1. Universe: SPY, QQQ, IWM, EFA, EEM, TLT, IEF, LQD, GLD, DBC, VNQ. Decide on
   the last NYSE session of each month.
2. For each ETF compute total returns over 21, 63 and 252 sessions (about 1, 3
   and 12 months) from adjusted closes up to the decision date.
3. Signal s_i = average of the three signs (+1 if return > 0, -1 if < 0, 0 if
   exactly 0). It takes the values -1, -1/3, +1/3 or +1, so the position can be
   short.
4. Estimate each ETF's volatility as the standard deviation of its daily
   returns over the last 60 sessions, annualised with sqrt(252).
5. Raw weight w_i = s_i * (0.15 / vol_i) / 11, i.e. a 15% annualised risk
   target per asset, divided equally across the 11 assets.
6. Cap each |w_i| at 0.5. If the sum of absolute weights exceeds 2, scale all
   weights down proportionally so that it equals 2.
7. Cash earns nothing. Hold the weights until the next month-end. Skip an ETF
   (weight 0) if it has fewer than 253 sessions of history.

Implementation notes
* An N-session return is close[t] / close[t-N] - 1 on adjusted closes (a
  252-session return needs 253 prices). lookback = 300 sessions covers it.
* Volatility is the sample standard deviation (ddof=1) of the last 60 daily
  simple returns, times sqrt(252).
* An ETF with fewer than 253 non-missing closes in the window, or with a
  NaN / zero volatility, gets weight 0.
* The engine's forced first decision (not a month-end) uses the same rules on
  the latest close.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LOOKBACKS = (21, 63, 252)
VOL_WINDOW = 60
TARGET_VOL = 0.15
N_ASSETS = 11
MAX_ABS_WEIGHT = 0.5
MAX_GROSS = 2.0
MIN_HISTORY = 253


class Strategy(BaseStrategy):
    universe = ["SPY", "QQQ", "IWM", "EFA", "EEM", "TLT", "IEF", "LQD", "GLD", "DBC", "VNQ"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        raw: dict[str, float] = {t: 0.0 for t in self.universe}
        for t in self.universe:
            if t not in prices.columns:
                continue
            px = prices[t].dropna()
            if len(px) < MIN_HISTORY:
                continue
            last = float(px.iloc[-1])
            signs = []
            for n in LOOKBACKS:
                past = float(px.iloc[-1 - n])
                if past <= 0.0 or not math.isfinite(past):
                    signs = []
                    break
                signs.append(float(np.sign(last / past - 1.0)))
            if len(signs) != len(LOOKBACKS):
                continue
            signal = sum(signs) / len(signs)
            daily = px.pct_change().iloc[-VOL_WINDOW:]
            vol = float(daily.std()) * math.sqrt(252.0)
            if not math.isfinite(vol) or vol <= 0.0:
                continue
            w = signal * (TARGET_VOL / vol) / N_ASSETS
            raw[t] = float(min(max(w, -MAX_ABS_WEIGHT), MAX_ABS_WEIGHT))

        gross = sum(abs(w) for w in raw.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross
            raw = {t: w * scale for t, w in raw.items()}
        return {t: float(w) for t, w in raw.items()}
