"""Trend-component multi-asset allocation with a jump filter.

Paper: Wei, J., Gao, W., Su, Y. and Zhang, H. (2026), "Multiscale spillovers
and portfolio management in major assets: insights from a Jump, Oscillation
and Trend decomposition", Humanities and Social Sciences Communications.
doi:10.1057/s41599-026-09404-0

Rules (meta.json "rules"):
1. Universe: SPY, TLT, IEF, UUP, GLD, SLV, DBC. Decide on the last session of
   each week.
2. Trend component: the 50-session exponential moving average (span 50) of the
   adjusted close. Trend signal = sign of (EMA today / EMA 20 sessions ago - 1):
   +1 if positive, -1 if negative.
3. Jump flag: compute daily returns. For each asset, flag a jump if the largest
   absolute daily return over the last 10 sessions exceeds 3 times the standard
   deviation of daily returns over the 250 sessions before those 10. A flagged
   asset gets weight 0.
4. Raw weight for each unflagged asset = trend signal divided by its 60-session
   daily return standard deviation (inverse-volatility).
5. Scale all raw weights so that the sum of absolute weights equals 1.0. If
   every asset is flagged, hold all cash.
6. Expected to hold short positions in roughly 30-40% of asset slots, since the
   signal is long/short.

Implementation notes
* The EMA is pandas ewm(span=50, adjust=False), started at the first row of the
  300-session window (about 250 sessions of warm-up before it is used).
* Daily returns are simple close-to-close returns. The jump window is the last
  10 returns (ending at the decision date); the reference std uses the 250
  returns immediately before them (ending 11 sessions before the decision).
  Standard deviations are sample std (ddof=1, the pandas default).
* An EMA change of exactly zero, a non-finite signal or a zero/NaN volatility
  gives the asset no position (simplest reading; practically never happens).
* Rule 6 is a description, not a rule to implement.
* The engine's forced first decision is not a week-end; it is treated like any
  other decision.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

EMA_SPAN = 50
TREND_LAG = 20
JUMP_WINDOW = 10
JUMP_REF_WINDOW = 250
JUMP_MULT = 3.0
VOL_WINDOW = 60
GROSS = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "TLT", "IEF", "UUP", "GLD", "SLV", "DBC"]
    rebalance = "W"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        ema = prices.ewm(span=EMA_SPAN, adjust=False).mean()
        trend = ema.iloc[-1] / ema.iloc[-1 - TREND_LAG] - 1.0
        rets = prices.pct_change().iloc[1:]

        recent_max = rets.iloc[-JUMP_WINDOW:].abs().max()
        ref_std = rets.iloc[-(JUMP_WINDOW + JUMP_REF_WINDOW):-JUMP_WINDOW].std()
        vol = rets.iloc[-VOL_WINDOW:].std()

        raw: dict[str, float] = {}
        for t in self.universe:
            tr, mx, rs, v = float(trend[t]), float(recent_max[t]), float(ref_std[t]), float(vol[t])
            if not all(math.isfinite(x) for x in (tr, mx, rs, v)):
                continue
            if mx > JUMP_MULT * rs:  # jump flag
                continue
            if tr == 0.0 or v <= 0.0:
                continue
            raw[t] = float(np.sign(tr)) / v

        gross = sum(abs(w) for w in raw.values())
        if gross <= 0.0:
            return {t: 0.0 for t in self.universe}
        return {t: (GROSS * raw[t] / gross if t in raw else 0.0) for t in self.universe}
