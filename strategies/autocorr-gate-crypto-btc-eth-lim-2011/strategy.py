"""Significance-gated rolling autocorrelation rule on BTC and ETH.

Paper: Lim, K.-P., Luo, W. and Kim, J. H. (2011), "Are US stock index returns
predictable? Evidence from automatic autocorrelation-based tests", Applied
Economics. doi:10.1080/00036846.2011.613782
(The paper defines no trading rule; the rule below is the library's own
construction from its abstract. See meta.json "replication".)

Rules (meta.json "rules"):
1. Each UTC day, for each coin separately, take the last 365 daily log returns
   up to and including today.
2. Compute the lag-1 sample autocorrelation rho of these returns and its
   z-statistic z = rho * sqrt(365).
3. If |z| <= 1.96, the coin's target weight is 0 (flat).
4. If z > 1.96 (significant positive autocorrelation), hold +0.5 if today's
   return is positive and -0.5 if it is negative (momentum).
5. If z < -1.96 (significant negative autocorrelation), hold -0.5 if today's
   return is positive and +0.5 if it is negative (reversal).
6. Each coin has a maximum absolute weight of 0.5, so gross exposure is at
   most 1. Remaining capital is cash earning nothing.
7. Rebalance daily; the engine executes at the next session's close.

Implementation notes
* Crypto runs on the 24/7 calendar: one row per UTC day. 365 log returns need
  366 closes, so lookback = 366. If a coin has fewer than 366 valid closes, its
  weight is 0.
* rho = sum_{t=2..N} (r_t - m)(r_{t-1} - m) / sum_{t=1..N} (r_t - m)^2, with m
  the mean of the N = 365 returns (extraction notes).
* If today's return is exactly zero, or the variance is zero, the direction is
  undefined and the weight is 0 (simplest reading).
* The target weights are returned every day, as rule 7 says, so positions are
  reset to exactly +/-0.5 or 0 each session.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 365
Z_CRIT = 1.96
SIZE = 0.5


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD"]
    rebalance = "D"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            out[t] = self._coin_weight(prices[t])
        return out

    @staticmethod
    def _coin_weight(close: pd.Series) -> float:
        px = close.to_numpy(dtype=float)[-(WINDOW + 1):]
        if len(px) < WINDOW + 1 or not np.all(np.isfinite(px)) or np.any(px <= 0.0):
            return 0.0
        r = np.diff(np.log(px))
        d = r - r.mean()
        den = float(np.sum(d * d))
        if den <= 0.0:
            return 0.0
        rho = float(np.sum(d[1:] * d[:-1])) / den
        z = rho * math.sqrt(WINDOW)
        last = float(r[-1])
        if not math.isfinite(z) or abs(z) <= Z_CRIT or last == 0.0:
            return 0.0
        direction = 1.0 if last > 0.0 else -1.0
        if z < 0.0:
            direction = -direction
        return float(SIZE * direction)
