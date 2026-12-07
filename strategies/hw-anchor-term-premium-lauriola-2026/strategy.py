"""Macro-anchored short-rate model term-premium timing of 10-year Treasuries.

Paper: Lauriola, S. (2026), "The Macro Anchor as a Short-Rate Central Tendency:
Bond Risk Premia and an Empirical-Design Decomposition", SSRN Working Paper.
doi:10.2139/ssrn.7684104

Rules (meta.json "rules"):
1. Data: daily closes of ^TNX and ^IRX (both quoted as annual yields in percent;
   divide by 100) and the adjusted close of IEF. Decisions are made on the last
   session of each month.
2. Anchor (central tendency) on any day t: theta_t = the mean of ^IRX/100 over
   the 252 sessions ending on day t.
3. Pure-expectations 10-year yield on day t, from a Vasicek/Hull-White-type
   mean-reverting short rate with speed a = 0.15 per year and horizon T = 10
   years. Let B = (1 - exp(-a*T)) / (a*T), which is about 0.518. Then
   y_exp_t = theta_t + (r_t - theta_t) * B, where r_t = ^IRX/100 on day t.
   Convexity terms are ignored.
4. Term-premium signal on day t: s_t = ^TNX_t/100 - y_exp_t.
5. At each month-end, compute s_t for each of the last 252 sessions (each using
   its own trailing 252-session anchor), and compute their mean m.
6. If today's signal s is greater than m, hold IEF at weight 1.0 (100% of NAV).
   Otherwise hold weight 0 in IEF; that capital stays in uninvested cash, which
   earns nothing.
7. ^TNX and ^IRX always have weight 0. Forward-fill missing yield values (at
   most 5 sessions) before computing anything.

Implementation notes
* The anchor is a rolling 252-session mean (full window required), so 252 values
  of s need 252 + 251 = 503 rows; lookback = 520 leaves a small margin.
* If fewer than 252 valid s values exist in the window (not enough history, or
  gaps longer than 5 sessions), or today's s is NaN, IEF gets weight 0.
* ^IRX values at or below zero (2015-2016) are used as they are.
* The engine's forced first decision is not a month-end; the rule is applied on
  that date's close all the same.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

ANCHOR_WINDOW = 252
SIGNAL_WINDOW = 252
SPEED_A = 0.15
HORIZON_T = 10.0
B = (1.0 - math.exp(-SPEED_A * HORIZON_T)) / (SPEED_A * HORIZON_T)
FFILL_LIMIT = 5
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["IEF", "^TNX", "^IRX"]
    rebalance = "M"
    lookback = 520

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {"IEF": 0.0, "^TNX": 0.0, "^IRX": 0.0}

        yields = prices[["^TNX", "^IRX"]].ffill(limit=FFILL_LIMIT) / 100.0
        short_rate = yields["^IRX"]
        theta = short_rate.rolling(ANCHOR_WINDOW).mean()
        y_exp = theta + (short_rate - theta) * B
        signal = yields["^TNX"] - y_exp

        recent = signal.iloc[-SIGNAL_WINDOW:]
        if len(recent) < SIGNAL_WINDOW or recent.isna().any():
            return flat

        s_today = float(recent.iloc[-1])
        m = float(recent.mean())
        if not (math.isfinite(s_today) and math.isfinite(m)):
            return flat

        if s_today > m:
            return {"IEF": WEIGHT, "^TNX": 0.0, "^IRX": 0.0}
        return flat
