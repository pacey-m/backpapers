"""Sliding-window state-conditioned position learner on SPY.

Paper: Aldridge, I. (2026), "Building AI Agents for Nonstationary Environments
in Finance and Beyond", arXiv:2612.30728.

Rules (meta.json "rules"):
1. Each day t, compute the trend bit: 1 if SPY close is above its 20-day
   exponential moving average (span 20, adjust=False), else 0.
2. Compute the volatility bit: 1 if the absolute close-to-close log return of
   day t exceeds the median of the same quantity over the previous 60
   sessions, else 0. This is a close-only proxy for the Parkinson range
   estimator.
3. State s_t = 2*trend + vol, in {0,1,2,3}.
4. Candidate positions are w in {0, 0.5, 1, -0.5}.
5. Using the history window, find all past days u < t (with a known next-day
   return R_{u+1}) whose state equals s_t, and keep the 30 most recent. If
   fewer than 5 exist, target 0.
6. Estimate the value of each candidate w as
   w * mean(R_{u+1} over those 30 days) - 0.0002 * |w - current_position|.
7. Target weight = the candidate with the highest estimated value. Ties go to
   the smaller absolute weight.
8. Rebalance daily. The weight is applied to the next session's return, with
   execution at the next close per the engine.
9. Rest of capital is in cash with no interest.

Implementation notes
* The "history window" is the lookback window passed by the engine (700
  sessions). The EMA (adjust=False) is seeded at the first row of the window;
  with 700 rows it has fully converged by the decision date.
* The vol bit of day u compares |ln(c_u / c_{u-1})| with the median of the 60
  values for u-60 .. u-1. Days without 60 previous values have no state and
  are never matched; if day t itself has no state, the target is 0.
* R_{u+1} = close[u+1] / close[u] - 1 (simple return, as in the extraction
  notes); it is known for every u < t.
* current_position is the SPY weight held at the close of t (ctx.holdings,
  0 if flat), which includes price drift since the last trade.
* Ties are broken by checking candidates in order of increasing absolute
  weight (0, 0.5, -0.5, 1) and replacing only on a strictly higher value; a
  tie between +0.5 and -0.5 (both |w| = 0.5) therefore goes to +0.5.
* The target is returned every day (daily rebalancing), as the rules say.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

EMA_SPAN = 20
VOL_WINDOW = 60
SAME_STATE_DAYS = 30
MIN_OBS = 5
COST = 0.0002
CANDIDATES = [0.0, 0.5, -0.5, 1.0]  # ordered by absolute weight for tie-breaking


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices["SPY"].dropna()
        if len(close) < VOL_WINDOW + 2:
            return {"SPY": 0.0}

        ema = close.ewm(span=EMA_SPAN, adjust=False).mean()
        trend = (close > ema).astype(float)

        abs_ret = np.log(close).diff().abs()
        prev_median = abs_ret.rolling(VOL_WINDOW, min_periods=VOL_WINDOW).median().shift(1)
        valid = abs_ret.notna() & prev_median.notna()
        vol = (abs_ret > prev_median).astype(float)
        state = (2.0 * trend + vol).where(valid)

        s_t = state.iloc[-1]
        if pd.isna(s_t):
            return {"SPY": 0.0}

        next_ret = close.shift(-1) / close - 1.0  # R_{u+1}, indexed at u
        past_state = state.iloc[:-1]
        past_ret = next_ret.iloc[:-1]
        mask = (past_state == s_t) & past_ret.notna()
        sample = past_ret[mask].iloc[-SAME_STATE_DAYS:]
        if len(sample) < MIN_OBS:
            return {"SPY": 0.0}

        mean_ret = float(sample.mean())
        if not math.isfinite(mean_ret):
            return {"SPY": 0.0}

        current = float(ctx.holdings.get("SPY", 0.0))
        best_w = CANDIDATES[0]
        best_v = best_w * mean_ret - COST * abs(best_w - current)
        for w in CANDIDATES[1:]:
            v = w * mean_ret - COST * abs(w - current)
            if v > best_v:
                best_w, best_v = w, v
        return {"SPY": float(best_w)}
