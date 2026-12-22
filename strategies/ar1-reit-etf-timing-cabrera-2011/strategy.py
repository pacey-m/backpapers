"""Rolling AR(1) forecast trading rule on international real estate ETFs.

Paper: Cabrera, J., Wang, T. and Yang, J. (2011), "Linear and Nonlinear
Predictablity of International Securitized Real Estate Returns: A Reality
Check", Journal of Real Estate Research. doi:10.1080/10835547.2011.12091317

Rules (meta.json "rules"):
1. Universe: VNQ, RWX, VNQI, each given an equal slice of 1/3 of NAV.
2. Each trading day t, compute the daily simple returns of each ETF over the
   last 500 sessions (use fewer if the history is shorter, but at least 250).
3. For each ETF, fit OLS r(s+1) = a + b*r(s) over the window and compute the
   forecast f = a + b*r(t).
4. If f > 0, the target weight is +1/3. If f < 0, the target weight is -1/3.
   If an ETF has insufficient history, its weight is 0.
5. Gross exposure is at most 1. Rebalance daily, with execution at the next
   close as the engine does.

Implementation notes
* Returns are pct_change of adjusted closes; NaNs are dropped per ticker.
  The window is the last 500 daily returns (lookback = 501 prices). Within the
  window the regression uses the consecutive pairs (r(s), r(s+1)), and r(t) is
  the latest return (the decision date's).
* Ambiguities resolved simply: a forecast of exactly 0, or a window whose
  returns have zero variance (slope undefined), gives weight 0.
* The full target weights are returned every day, so drifted positions are
  reset to +/-1/3 at each daily rebalance.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 500
MIN_RETURNS = 250
SLICE = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["VNQ", "RWX", "VNQI"]
    rebalance = "D"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            if t not in prices.columns:
                out[t] = 0.0
                continue
            r = prices[t].pct_change().dropna().iloc[-WINDOW:].to_numpy(dtype=float)
            r = r[np.isfinite(r)]
            if len(r) < MIN_RETURNS:
                out[t] = 0.0
                continue
            x = r[:-1]
            y = r[1:]
            x_mean = float(x.mean())
            y_mean = float(y.mean())
            var_x = float(((x - x_mean) ** 2).sum())
            if var_x <= 0.0:
                out[t] = 0.0
                continue
            b = float(((x - x_mean) * (y - y_mean)).sum()) / var_x
            a = y_mean - b * x_mean
            f = a + b * float(r[-1])
            if not np.isfinite(f):
                out[t] = 0.0
            elif f > 0.0:
                out[t] = SLICE
            elif f < 0.0:
                out[t] = -SLICE
            else:
                out[t] = 0.0
        return out
