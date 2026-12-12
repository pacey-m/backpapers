"""Anticipated jump risk shift timing (VIX9D proxy).

Paper: Hizmeri, R., Kostakis, A. and Sarno, L. (2026), "The Anticipated Jump
Risk Premium", SSRN working paper. doi:10.2139/ssrn.7774939

Rules (meta.json "rules"):
1. Signal series: the daily close of ^VIX9D. Trade series: SPY.
2. On each session t, compute the shift x_t = |ln(VIX9D_t / VIX9D_{t-1})|, the
   absolute daily log change of the 9-day VIX.
3. Compute the threshold q_t as the 75th percentile of x over the trailing 252
   sessions ending on and including t.
4. If x_t >= q_t (a top-quartile shift), set the target weight of SPY to 1.0
   (100% of NAV).
5. Otherwise set the target weight of SPY to 0 and hold cash (uninvested cash
   earns nothing).
6. ^VIX9D always has weight 0. Decisions are made every session (rebalance D).
   The engine fills the order at the next session's close, so each position
   covers the session after that.

Implementation notes
* ^VIX9D is aligned to the SPY (NYSE) sessions that ``prices`` already uses; a
  single missing value is forward-filled (at most one day). If VIX9D is still
  missing or non-positive on t or t-1, x_t is undefined and SPY gets weight 0.
* Warm-up: until the last 252 x values (x_t included) are all valid, SPY gets
  weight 0. 252 shifts need 253 closes; lookback = 300 leaves room.
* q_t is numpy's percentile with linear interpolation over those 252 values.
* A full SPY weight of 1.0 drifts to exactly 1.0, so re-sending it every day
  causes no trades; only switches between 1.0 and 0 trade.
* No ^VIX fallback is coded: the universe is fixed to ^VIX9D as in meta.json.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "^VIX9D"
TRADE = "SPY"
WINDOW = 252
PERCENTILE = 75.0
INVESTED = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "^VIX9D"]
    rebalance = "D"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {TRADE: 0.0, SIGNAL: 0.0}
        vix = prices[SIGNAL].ffill(limit=1)
        vix = vix.where(vix > 0.0)
        shifts = np.log(vix).diff().abs()

        window = shifts.iloc[-WINDOW:]
        if len(window) < WINDOW or window.isna().any():
            return flat

        values = window.to_numpy(dtype=float)
        x_t = values[-1]
        q_t = float(np.percentile(values, PERCENTILE, method="linear"))
        if not np.isfinite(x_t) or not np.isfinite(q_t):
            return flat

        return {TRADE: INVESTED if x_t >= q_t else 0.0, SIGNAL: 0.0}
