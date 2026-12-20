"""Time-series momentum on a cross-asset ETF panel.

Paper: Bandyopadhyay, K. (2026), "tsmom-panel-study: pre-registered test of
time-series momentum on a cross-asset ETF panel", OSF Preprints.
doi:10.17605/OSF.IO/W86XT

Rules (meta.json "rules"):
1. At each month-end, for each of the 18 ETFs compute the trailing 252-session
   total return from adjusted closes (price today divided by price 252
   sessions ago, minus 1).
2. Signal is +1 if that return is positive and -1 if it is negative (0 if
   there is not enough history).
3. Estimate each ETF's annualised volatility from the last 60 daily returns
   (standard deviation times sqrt(252)). Floor the volatility at 2%.
4. Raw weight = signal * (10% / volatility) / 18, i.e. each asset targets a
   10% annualised volatility contribution divided by the number of assets.
5. If the sum of absolute weights exceeds 2, scale all weights down
   proportionally so it equals 2. Cash earns nothing.
6. Hold the weights until the next month-end rebalance; trades execute at the
   next session's close.

Implementation notes
* "Price 252 sessions ago" is the close 252 rows before the decision date's
  close, so an ETF needs 253 valid closes; otherwise its signal (and weight)
  is 0. lookback = 300 sessions covers that comfortably.
* A trailing return of exactly zero gets signal 0 (neither positive nor
  negative), the simplest reading of rule 2.
* Volatility is the sample standard deviation (ddof=1) of the last 60 simple
  daily returns. An ETF without 60 valid returns gets weight 0.
* The divisor is always 18 (the full panel), not the number of valid signals.
* The engine's forced first decision is not a month-end; the same rules are
  applied to the latest close there.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_SESSIONS = 252
VOL_WINDOW = 60
VOL_FLOOR = 0.02
TARGET_VOL = 0.10
N_ASSETS = 18
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = [
        "SPY", "QQQ", "IWM", "EFA", "EEM", "VNQ", "TLT", "IEF", "SHY",
        "LQD", "HYG", "GLD", "SLV", "DBC", "USO", "UUP", "FXE", "FXY",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        raw: dict[str, float] = {}
        for t in self.universe:
            if t not in prices.columns:
                raw[t] = 0.0
                continue
            px = prices[t]
            if len(px) < MOM_SESSIONS + 1:
                raw[t] = 0.0
                continue
            p_now = float(px.iloc[-1])
            p_then = float(px.iloc[-(MOM_SESSIONS + 1)])
            if not (math.isfinite(p_now) and math.isfinite(p_then)) or p_then <= 0.0:
                raw[t] = 0.0
                continue
            ret = p_now / p_then - 1.0
            signal = 1.0 if ret > 0.0 else (-1.0 if ret < 0.0 else 0.0)

            daily = px.iloc[-(VOL_WINDOW + 1):].pct_change().iloc[1:]
            if daily.notna().sum() < VOL_WINDOW:
                raw[t] = 0.0
                continue
            vol = float(daily.std()) * math.sqrt(252.0)
            if not math.isfinite(vol):
                raw[t] = 0.0
                continue
            vol = max(vol, VOL_FLOOR)
            raw[t] = signal * (TARGET_VOL / vol) / N_ASSETS

        gross = sum(abs(w) for w in raw.values())
        scale = MAX_GROSS / gross if gross > MAX_GROSS else 1.0
        return {t: float(w * scale) for t, w in raw.items()}
