"""Gold variance-ratio momentum/reversal switch.

Paper: Ntim, C. G., English, J., Nwachukwu, J. C. and Wang, Y. (2015), "On the
efficiency of the global gold markets", International Review of Financial
Analysis. doi:10.1016/j.irfa.2015.03.013

Rules (meta.json "rules"):
1. At each week-end (last session of the week), take the last 500 sessions of
   GC=F daily closes and compute daily log returns r1.
2. Compute the overlapping 5-day log returns r5 from the same window.
3. Variance ratio VR = Var(r5) / (5 * Var(r1)), using sample variances (the
   simple Lo-MacKinlay ratio without bias correction).
4. Compute the signal return S = log(close_t / close_{t-5}), the most recent
   5-session return.
5. If VR > 1.05, set the GC=F weight to +1 if S > 0 and to -1 if S < 0
   (trend following).
6. If VR < 0.95, set the weight to -1 if S > 0 and to +1 if S < 0 (reversal).
7. If 0.95 <= VR <= 1.05, or S is exactly 0, set the weight to 0 (flat).
8. Hold the weight until the next week-end. Uninvested capital stays in cash
   earning nothing.

Implementation notes
* The window is the last 500 closes (the decision date's close included):
  499 daily log returns r1 and 495 overlapping 5-day log returns
  r5 = log(close_i / close_{i-5}) inside the window. Sample variances use ddof=1.
* Log returns are taken on the back-adjusted continuous series, so every return
  is a real return of the contract held.
* lookback = 505 sessions (per the extraction notes). If fewer than 500 valid
  closes are available, or any close is missing or non-positive, or a variance
  is zero, the weight is 0 (flat).
* The engine's forced first decision is not a week-end; the same rule is
  applied there.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "GC=F"
WINDOW = 500
HORIZON = 5
UPPER = 1.05
LOWER = 0.95


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "W"
    lookback = 505

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].iloc[-WINDOW:].to_numpy(dtype=float)
        if len(close) < WINDOW or not np.all(np.isfinite(close)) or np.any(close <= 0.0):
            return {TICKER: 0.0}

        logp = np.log(close)
        r1 = np.diff(logp)
        r5 = logp[HORIZON:] - logp[:-HORIZON]
        var1 = float(np.var(r1, ddof=1))
        var5 = float(np.var(r5, ddof=1))
        if not (np.isfinite(var1) and np.isfinite(var5)) or var1 <= 0.0:
            return {TICKER: 0.0}

        vr = var5 / (HORIZON * var1)
        s = float(logp[-1] - logp[-1 - HORIZON])
        if s == 0.0 or not np.isfinite(s):
            return {TICKER: 0.0}

        direction = 1.0 if s > 0.0 else -1.0
        if vr > UPPER:
            return {TICKER: direction}
        if vr < LOWER:
            return {TICKER: -direction}
        return {TICKER: 0.0}
