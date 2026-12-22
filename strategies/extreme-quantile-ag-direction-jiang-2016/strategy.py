"""Extreme-quantile directional continuation in agricultural futures.

Paper: Jiang, H., Su, J.-J., Todorova, N. and Roca, E. (2016), "Spillovers and
Directional Predictability with a Cross-Quantilogram Analysis: The Case of U.S.
and Chinese Agricultural Futures", Journal of Futures Markets 36(12),
1231-1255. doi:10.1002/fut.21779

Rules (meta.json "rules"):
1. Each of the 4 futures gets a slot of 25% of NAV. Decide daily at the close.
2. For each future, compute the daily close-to-close return r_t.
3. Compute the 10th and 90th percentiles of that future's daily returns over
   the previous 500 sessions, excluding today.
4. If r_t is at or below the 10th percentile, target weight is -0.25 (short)
   for that future.
5. If r_t is at or above the 90th percentile, target weight is +0.25 (long).
6. Otherwise the target weight is 0 (flat).
7. Each position is thus held for the next session, and a new extreme signal
   renews it. Execution is at the next session close.
8. Expect the strategy to be flat in roughly 80% of future-days. Gross
   exposure is at most 1.

Implementation notes
* Returns are computed on the back-adjusted continuous series, so a roll does
  not create a jump.
* lookback = 502 prices give today's return plus the 500 returns before it.
  A future with fewer than 500 valid prior returns, or a missing return today,
  gets weight 0.
* Percentiles use numpy's percentile with linear interpolation.
* The full target (+0.25, -0.25 or 0) is returned every session. When a signal
  repeats, this resets the position to exactly 25% of NAV. That is the simplest
  reading of "target weight".
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SLOT = 0.25
WINDOW = 500
LOW_Q = 10.0
HIGH_Q = 90.0


class Strategy(BaseStrategy):
    universe = ["ZS=F", "ZW=F", "ZC=F", "YO=F"]
    rebalance = "D"
    lookback = WINDOW + 2

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        returns = prices.pct_change()
        out: dict[str, float] = {}
        for t in self.universe:
            r = returns[t]
            r_t = float(r.iloc[-1])
            prior = r.iloc[-(WINDOW + 1):-1].to_numpy(dtype=float)
            prior = prior[np.isfinite(prior)]
            if not np.isfinite(r_t) or len(prior) < WINDOW:
                out[t] = 0.0
                continue
            low = float(np.percentile(prior, LOW_Q, method="linear"))
            high = float(np.percentile(prior, HIGH_Q, method="linear"))
            if r_t <= low:
                out[t] = -SLOT
            elif r_t >= high:
                out[t] = SLOT
            else:
                out[t] = 0.0
        return out
