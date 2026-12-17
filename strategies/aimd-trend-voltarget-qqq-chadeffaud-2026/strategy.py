"""Trend-gated, volatility-targeted Nasdaq-100 (QQQ) with an AIMD throttle.

Paper: Chadeffaud, M. (2026), "Passing a Two-Phase Capital Evaluation as a
First-Passage Problem: Sizing-Invariant Ceilings, a Path-Exact Judge, and
Machine Learning as a Hypothesis Generator", Zenodo preprint.
doi:10.5281/zenodo.25088621

Rules (meta.json "rules"):
1. Decide each day at the close of day t using closes up to and including t;
   trades execute at the next session's close.
2. Trend filter: on = QQQ close at t is above the simple average of its last
   200 closes, including t. If off, target weight = 0 (flat).
3. Volatility estimate v = standard deviation of the last 60 daily log returns
   of QQQ, up to t.
4. Volatility gate: g = 0.5 if v exceeds the 70th percentile of its own past
   values (expanding window, requires at least 120 past observations);
   otherwise g = 1.
5. AIMD multiplier m starts at 1. Each day, compute the strategy's own return
   r = (weight held during that day) * (QQQ simple return of that day). If the
   weight was 0 or r >= 0: reset the loss counter k to 0 and set
   m = min(1.25, m + 0.25). If r < 0: k = k + 1, and if k >= 2 set
   m = max(0.25, 0.5*m); k is not reset after a cut. A single losing day
   leaves m unchanged.
6. Drawdown de-risking: compute the strategy's compounded equity from the start
   of the history (replayed from the simulated daily returns). If equity is
   more than 7% below its running peak, the volatility target is 1.0% per day;
   otherwise it is 1.6% per day.
7. Target weight = trend_on * (target / v) * m * g, capped at 2.0 (and at
   least 0). Never short.
8. Remaining capital stays in cash earning nothing.

Implementation notes
* The state (m, k, equity, running peak) is replayed on every call from the
  first row of the ``prices`` window (lookback = 700 sessions), starting at
  m = 1, k = 0, equity = 1. "Start of the history" is therefore the start of
  the rolling window, which keeps the strategy stateless and deterministic.
* Weight held during day i (close i-1 to close i): with the one-session
  execution lag of rule 1, a decision at the close of day j fills at the close
  of j+1 and is held from there, so the weight held during day i is the
  target decided at day i-2 (0 before any decision exists).
* Each day the state is first updated with that day's simulated return, then
  the target for the day is computed with the updated m and drawdown.
* Until 200 closes and 60 log returns exist in the window the target is 0
  (flat). The volatility gate is skipped (g = 1) until 120 past volatility
  observations exist.
* "Past values" of v for the percentile are the values strictly before t;
  the percentile uses linear interpolation. The standard deviation uses
  pandas' default sample estimator (ddof = 1).
* The simulated returns ignore costs and drift between rebalances; the
  target is re-sent every day as the rules define a daily target weight.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "QQQ"
SMA_WINDOW = 200
VOL_WINDOW = 60
GATE_MIN_OBS = 120
GATE_PCT = 0.70
GATE_FACTOR = 0.5
M_START = 1.0
M_STEP = 0.25
M_MAX = 1.25
M_MIN = 0.25
M_CUT = 0.5
LOSS_STREAK = 2
DD_LIMIT = 0.07
TARGET_NORMAL = 0.016
TARGET_DD = 0.010
MAX_WEIGHT = 2.0


class Strategy(BaseStrategy):
    universe = ["QQQ"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close_s = prices[TICKER].astype(float).reset_index(drop=True)
        close = close_s.to_numpy()
        n = len(close)

        simple = close_s.pct_change().to_numpy()
        log_ret = np.log(close_s / close_s.shift(1))
        vol_s = log_ret.rolling(VOL_WINDOW).std()
        vol = vol_s.to_numpy()
        thresh = (
            vol_s.shift(1).expanding(min_periods=GATE_MIN_OBS).quantile(GATE_PCT).to_numpy()
        )
        sma = close_s.rolling(SMA_WINDOW).mean().to_numpy()

        decided = np.zeros(n)
        m, k = M_START, 0
        equity, peak = 1.0, 1.0
        for i in range(n):
            if i >= 1:
                held = decided[i - 2] if i >= 2 else 0.0
                ret = simple[i]
                r = held * ret if math.isfinite(ret) else 0.0
                if held == 0.0 or r >= 0.0:
                    k = 0
                    m = min(M_MAX, m + M_STEP)
                else:
                    k += 1
                    if k >= LOSS_STREAK:
                        m = max(M_MIN, M_CUT * m)
                equity *= 1.0 + r
                peak = max(peak, equity)

            target = TARGET_DD if equity < peak * (1.0 - DD_LIMIT) else TARGET_NORMAL
            v = vol[i]
            w = 0.0
            if (
                i >= SMA_WINDOW - 1
                and math.isfinite(v)
                and v > 0.0
                and math.isfinite(sma[i])
                and close[i] > sma[i]
            ):
                g = GATE_FACTOR if (math.isfinite(thresh[i]) and v > thresh[i]) else 1.0
                w = min(MAX_WEIGHT, max(0.0, target / v * m * g))
            decided[i] = w

        out = float(decided[-1]) if n > 0 else 0.0
        if not math.isfinite(out):
            out = 0.0
        return {TICKER: out}
