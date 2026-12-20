"""Cross-asset futures 6-month sign momentum.

Paper: Lekhal, M. and El Oubani, A. (2020), "Does the Adaptive Market
Hypothesis explain the evolution of emerging markets efficiency? Evidence from
the Moroccan financial market", Heliyon. doi:10.1016/j.heliyon.2020.e04429

Rules (meta.json "rules"):
1. Universe: ES=F, NQ=F, ZN=F, CL=F, GC=F, 6E=F, 6J=F. Decide on the last NYSE
   session of each month.
2. Signal: the 6-month return of each future, computed from its back-adjusted
   close on the current month-end versus the close 126 sessions earlier.
   Signal = +1 if the return is above 0, -1 if below 0 (0 if exactly 0).
3. Risk estimate: the standard deviation of each future's daily returns over
   the last 60 sessions.
4. Weights: each future gets a raw weight of signal / vol_i. Scale all raw
   weights so that each slice has equal risk, i.e.
   weight_i = signal_i * (target_vol/7) / vol_i_annualised, using
   target_vol = 10% annualised portfolio vol
   (vol_i_annualised = daily vol * sqrt(252)).
5. Cap each |weight_i| at 0.75 (but the sum of absolute weights must be at
   most 2; if above 2, scale all weights down proportionally).
6. Hold until the next month-end. No cash interest. The portfolio is long and
   short.

Implementation notes
* 6-month return = close[t] / close[t-126] - 1 on back-adjusted prices
  (a ratio, so valid for back-adjusted series).
* Volatility is the sample standard deviation (ddof=1) of the last 60 daily
  simple returns.
* Slices are fixed at target_vol/7 each, even when some signals are zero.
* A future with fewer than 127 priced observations, a NaN input, or zero vol
  gets weight 0.
* The engine's forced first decision is not a month-end; the latest close
  stands in for the month-end close there.
* lookback = 150 sessions covers the 127 rows needed for the signal.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_SESSIONS = 126
VOL_SESSIONS = 60
TARGET_VOL = 0.10
N_SLICES = 7
MAX_WEIGHT = 0.75
MAX_GROSS = 2.0
ANNUAL = 252


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "ZN=F", "CL=F", "GC=F", "6E=F", "6J=F"]
    rebalance = "M"
    lookback = 150

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        slice_vol = TARGET_VOL / N_SLICES
        out: dict[str, float] = {}
        for t in self.universe:
            series = prices[t].dropna()
            if len(series) < MOM_SESSIONS + 1:
                out[t] = 0.0
                continue
            now = float(series.iloc[-1])
            past = float(series.iloc[-1 - MOM_SESSIONS])
            if not (math.isfinite(now) and math.isfinite(past)) or past <= 0.0:
                out[t] = 0.0
                continue
            ret = now / past - 1.0
            signal = 1.0 if ret > 0.0 else (-1.0 if ret < 0.0 else 0.0)
            daily_vol = float(series.pct_change().iloc[-VOL_SESSIONS:].std())
            if signal == 0.0 or not math.isfinite(daily_vol) or daily_vol <= 0.0:
                out[t] = 0.0
                continue
            w = signal * slice_vol / (daily_vol * math.sqrt(ANNUAL))
            out[t] = float(max(-MAX_WEIGHT, min(MAX_WEIGHT, w)))

        gross = sum(abs(w) for w in out.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross
            out = {t: float(w * scale) for t, w in out.items()}
        return out
