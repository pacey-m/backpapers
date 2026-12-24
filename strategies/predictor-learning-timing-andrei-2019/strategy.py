"""Return-predictor learning position on SPY (long/short).

Paper: Andrei, D. and Hasler, M. (2019), "Dynamic Attention Behavior Under
Return Predictability", Management Science. doi:10.1287/mnsc.2019.3328
(A price-only trading version of the paper's theory; see meta.replication.)

Rules (meta.json "rules"):
1. At each week-end session, use the last 500 daily SPY closes (about 2 years).
2. Predictor x_t = SPY 21-session trailing return. Target y_t = SPY return over
   the next 5 sessions. Build pairs from all dates in the window where the
   5-day forward return is fully known at the decision date (overlapping).
3. Fit OLS y = a + b*x on those pairs. Compute the t-statistic of b, using the
   naive OLS standard error divided by sqrt(5) to adjust crudely for overlap.
4. Forecast mu = a + b*x_now, where x_now is the current 21-session return.
5. Shrinkage factor s = t^2/(1+t^2), which grows with the estimated strength of
   predictability and shrinks when uncertainty is high.
6. Weekly variance sigma2 = (std of the last 60 daily returns)^2 * 5.
7. Target weight in SPY = clip(s*mu/(5*sigma2), -1, 1), where 5 is the assumed
   risk aversion. The rest is cash. The position can be short.
8. Expected to be net short or flat a substantial part of the time, whenever
   the forecast turns negative.

Implementation notes
* A pair (x_t, y_t) uses only closes inside the 500-row window: x_t needs the
  close 21 sessions before t, y_t the close 5 sessions after t, so with 500
  closes there are 474 pairs.
* Rule 3 is followed literally: the naive OLS standard error of b,
  sqrt(SSR/(n-2) / sum((x - mean x)^2)), is divided by sqrt(5) before forming
  t = b / se. (A conventional overlap correction would multiply instead; the
  rule says divide, so we divide.)
* The standard deviation in rule 6 is the sample standard deviation (ddof=1).
* Per the extraction notes: fewer than 300 valid pairs, a degenerate regression
  (zero variance in x, non-finite t) or a non-positive variance gives weight 0.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 500
PRED_LAG = 21
HORIZON = 5
VOL_WINDOW = 60
RISK_AVERSION = 5.0
OVERLAP_ADJ = math.sqrt(5.0)
MIN_PAIRS = 300
MAX_ABS_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "W"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices["SPY"].iloc[-WINDOW:].to_numpy(dtype=float)
        n_rows = len(close)
        if n_rows < PRED_LAG + HORIZON + 2 or not np.all(np.isfinite(close)):
            return {"SPY": 0.0}

        # Pairs for t = PRED_LAG .. n_rows-1-HORIZON (forward return fully known).
        idx = np.arange(PRED_LAG, n_rows - HORIZON)
        x = close[idx] / close[idx - PRED_LAG] - 1.0
        y = close[idx + HORIZON] / close[idx] - 1.0
        n = len(x)
        if n < MIN_PAIRS:
            return {"SPY": 0.0}

        x_mean, y_mean = x.mean(), y.mean()
        sxx = float(((x - x_mean) ** 2).sum())
        if sxx <= 0.0:
            return {"SPY": 0.0}
        b = float(((x - x_mean) * (y - y_mean)).sum()) / sxx
        a = float(y_mean - b * x_mean)
        resid = y - (a + b * x)
        ssr = float((resid ** 2).sum())
        se_b = math.sqrt(ssr / (n - 2) / sxx) / OVERLAP_ADJ
        if not math.isfinite(se_b) or se_b <= 0.0:
            return {"SPY": 0.0}
        t_stat = b / se_b
        if not math.isfinite(t_stat):
            return {"SPY": 0.0}

        x_now = close[-1] / close[-1 - PRED_LAG] - 1.0
        mu = a + b * x_now
        s = t_stat ** 2 / (1.0 + t_stat ** 2)

        daily = np.diff(close)[-VOL_WINDOW:] / close[:-1][-VOL_WINDOW:]
        sigma2 = float(np.std(daily, ddof=1)) ** 2 * HORIZON
        if not math.isfinite(sigma2) or sigma2 <= 0.0:
            return {"SPY": 0.0}

        w = s * mu / (RISK_AVERSION * sigma2)
        if not math.isfinite(w):
            return {"SPY": 0.0}
        w = max(-MAX_ABS_WEIGHT, min(MAX_ABS_WEIGHT, w))
        return {"SPY": float(w)}
