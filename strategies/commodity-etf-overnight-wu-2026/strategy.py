"""Overnight-only holding of commodity ETFs.

Paper: Wu, Z. and Pinsky, E. (2026), "Overnight and Daytime Returns in
Commodity ETFs: Do Session Anomalies Survive Trading Costs and Multiple
Testing?", Commodities 5(4), 26. doi:10.3390/commodities5040026

Rules (meta.json "rules"):
1. Universe: DBA, DBB, DBC, DBE, DBO, GLD, SLV, USO and UNG, using 1-minute
   regular-hours bars.
2. Decision at 'close-1' (15:59 US Eastern) on every trading day: set target
   weights to 1/9 of NAV long in each of the nine ETFs. The orders fill one
   minute later, at the 16:00 close.
3. Decision at '09:30' on every trading day: set all target weights to 0
   (flat). The orders fill at 09:31, close to the open.
4. The portfolio is fully in cash during the trading day (09:31 to 15:59).
   Cash earns nothing.
5. There is no signal, filter, leverage or shorting. Gross exposure is 1.0
   overnight and 0 during the day.
6. If an ETF has no bar at a decision time, skip it for that leg and leave its
   weight at 0. Renormalise nothing.

Implementation notes
* The engine accepts clock-time decisions only from 09:31 (the end of the
  first regular-hours minute bar), so "09:30" cannot be used. The morning exit
  is scheduled at "09:31", the earliest allowed decision time, and fills at
  09:32: one minute later than rule 3 states, still "close to the open".
* "close-1" is used instead of the clock time 15:59, so on early-close days the
  entry is one minute before that day's actual close (it fills at the close).
* The leg is identified from ctx.time: a decision before noon is the morning
  exit, anything later is the close-1 entry.
* "No bar at a decision time" (rule 6) is read as: at the close-1 decision the
  latest completed 1-minute bar belongs to today's session and has a finite,
  positive close for that ETF. Otherwise that ETF gets weight 0 and the other
  weights stay at 1/9 (no renormalisation).
* The morning leg returns all weights at 0; no bar is needed to go flat, so
  every ETF is closed whatever its data.
* Each evening the weights are reset to exactly 1/9 (positions are closed
  every morning, so there is no drift to carry over).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["DBA", "DBB", "DBC", "DBE", "DBO", "GLD", "SLV", "USO", "UNG"]
WEIGHT = 1.0 / 9.0
MORNING_CUTOFF_HOUR = 12


class Strategy(BaseStrategy):
    universe = TICKERS
    rebalance = "I"
    decision_times = ["09:31", "close-1"]
    bar = "1Min"
    fields = ["close"]
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        if ctx.time is None or ctx.time.hour < MORNING_CUTOFF_HOUR:
            return flat  # morning leg: go to cash for the trading day

        # close-1 leg: long 1/9 in each ETF that has a bar now.
        if len(prices) == 0:
            return flat
        last_ts = prices.index[-1]
        if last_ts.normalize() != ctx.time.normalize():
            return flat  # no bar from today's session
        last = prices.iloc[-1]
        out: dict[str, float] = {}
        for t in self.universe:
            px = last.get(t)
            ok = px is not None and math.isfinite(float(px)) and float(px) > 0.0
            out[t] = WEIGHT if ok else 0.0
        return out
