"""Rolling autocorrelation sign rule on equity index futures.

Paper: Rönkkö, M., Holmi, J., Niskanen, M. and Mättö, M. (2024), "The adaptive
markets hypothesis: Insights into small stock market efficiency", Applied
Economics. doi:10.1080/00036846.2024.2326039

Rules (meta.json "rules"):
1. Each decision day, for each of ES=F, NQ=F, RTY=F, YM=F, compute daily simple
   returns from the back-adjusted closes.
2. Estimate rho as the Pearson correlation between r(t) and r(t-1) over the
   last 250 daily returns (pairs ending at the decision date).
3. Let s = sign of the latest daily return r(t). If rho > 0, target direction =
   s (follow). If rho < 0, target direction = -s (fade). If rho is NaN or
   r(t) = 0, direction = 0.
4. Each market gets weight 0.25 * direction, so gross exposure is at most 1.
5. Rebalance daily; trades execute at the next session's close. Fewer than 251
   sessions of history means no position.

Implementation notes
* Returns are simple returns of the back-adjusted closes (futures returns are
  excess returns, so no cash leg is involved).
* "The last 250 daily returns (pairs ending at the decision date)" is read as
  250 pairs (r(k), r(k-1)), the last one being (r(t), r(t-1)). That needs 251
  returns, i.e. 252 closes. A market with fewer usable pairs gets no position;
  this covers rule 5's "fewer than 251 sessions" (read as returns) as well.
* rho is computed with np.corrcoef. If either series has zero variance, rho is
  treated as NaN (direction 0). rho exactly 0 is not covered by the rules and
  also gives direction 0 (the simplest reading).
* The target weights are sent every decision day (daily rebalance per rule 5);
  unchanged targets only cost the drift adjustment.
* lookback = 300 sessions comfortably contains the 252 closes needed.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 250          # number of (r(t), r(t-1)) pairs
SLEEVE = 0.25


def _direction(close: pd.Series) -> float:
    rets = close.dropna().pct_change().dropna()
    if len(rets) < WINDOW + 1:
        return 0.0
    r = rets.to_numpy(dtype=float)[-(WINDOW + 1):]
    current, lagged = r[1:], r[:-1]
    if not (np.all(np.isfinite(current)) and np.all(np.isfinite(lagged))):
        return 0.0
    if np.std(current) == 0.0 or np.std(lagged) == 0.0:
        return 0.0
    rho = float(np.corrcoef(current, lagged)[0, 1])
    last = float(r[-1])
    if not math.isfinite(rho) or last == 0.0 or rho == 0.0:
        return 0.0
    s = 1.0 if last > 0.0 else -1.0
    return s if rho > 0.0 else -s


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "RTY=F", "YM=F"]
    rebalance = "D"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            if t not in prices.columns:
                out[t] = 0.0
                continue
            out[t] = float(SLEEVE * _direction(prices[t]))
        return out
