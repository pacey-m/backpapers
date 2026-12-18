"""Gradual trading toward a trend aim portfolio (multi-asset ETFs).

Paper: Li, L., Liu, Q. and Yang, C. (2026), "Optimal Investment with Quadratic
Transaction Costs in a Multifactor and Stochastic Interest Rate Environment",
SIAM Journal on Financial Mathematics. doi:10.1137/26m1889473
(Loose proxy: the paper's optimal policy is replaced by a fixed-speed partial
adjustment toward a volatility-scaled trend aim portfolio.)

Rules (meta.json "rules"):
1. Decide on the last session of each month, using adjusted closes.
2. For each ETF compute r = total return over the last 252 sessions, skipping
   nothing. Compute vol = standard deviation of daily returns over the last 60
   sessions times sqrt(252).
3. Aim weight for ETF i: sign(r_i) * 0.10 / vol_i / 10 * 10 / sqrt(10), that is
   sign(r_i) * 0.10/(vol_i*sqrt(10)), with each absolute value capped at 0.30.
4. If the sum of absolute aim weights exceeds 1.5, scale all aim weights down
   proportionally so the gross is 1.5.
5. Target weights = current weights + 0.35 * (aim - current weights), a fixed
   trading speed of 35% of the gap per month. Current weights are the weights
   the strategy held after the previous decision; on the first decision they
   are 0.
6. Remaining capital stays in cash (no interest). Long and short positions are
   allowed. The expected time out of the market is small, and shorts are held
   whenever an ETF's 12-month return is negative.

Implementation notes
* Strategies may keep no state, so "current weights" are read from
  ctx.holdings: the positions actually held at the decision date, i.e. the
  previous decision's target weights after drifting with prices over the month.
  Tickers not held count as 0, so the first decision starts from 0. This is the
  simplest reading allowed by the contract; it differs from the un-drifted
  previous targets only by one month of price drift.
* r uses the close 252 sessions before the decision date (253 prices).
  vol is the sample standard deviation (ddof=1) of the last 60 daily returns.
* An ETF without 253 valid prices, or with zero/undefined vol, gets aim 0.
  sign(0) = 0, so a zero 12-month return also gives aim 0.
* The engine's forced first decision (two sessions before OOS_START) is not a
  month-end; the same rules are applied there with the latest close.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_WINDOW = 252
VOL_WINDOW = 60
TARGET_VOL = 0.10
N_ASSETS = 10
MAX_ABS_AIM = 0.30
MAX_GROSS_AIM = 1.5
SPEED = 0.35


class Strategy(BaseStrategy):
    universe = ["SPY", "EFA", "EEM", "TLT", "IEF", "LQD", "HYG", "GLD", "DBC", "VNQ"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        aim: dict[str, float] = {}
        for t in self.universe:
            px = prices[t].dropna() if t in prices.columns else pd.Series(dtype=float)
            if len(px) < MOM_WINDOW + 1:
                aim[t] = 0.0
                continue
            r = float(px.iloc[-1] / px.iloc[-1 - MOM_WINDOW] - 1.0)
            daily = px.pct_change().iloc[-VOL_WINDOW:]
            vol = float(daily.std()) * math.sqrt(252.0)
            if not np.isfinite(r) or not np.isfinite(vol) or vol <= 0.0:
                aim[t] = 0.0
                continue
            raw = float(np.sign(r)) * TARGET_VOL / (vol * math.sqrt(N_ASSETS))
            aim[t] = max(-MAX_ABS_AIM, min(MAX_ABS_AIM, raw))

        gross = sum(abs(w) for w in aim.values())
        if gross > MAX_GROSS_AIM:
            aim = {t: w * MAX_GROSS_AIM / gross for t, w in aim.items()}

        out: dict[str, float] = {}
        for t in self.universe:
            current = float(ctx.holdings.get(t, 0.0))
            if not np.isfinite(current):
                current = 0.0
            out[t] = float(current + SPEED * (aim[t] - current))
        return out
