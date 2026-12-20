"""Significance-gated rolling autocorrelation rule on US index ETFs.

Paper: Lim, K.-P., Luo, W. and Kim, J. H. (2011), "Are US stock index returns
predictable? Evidence from automatic autocorrelation-based tests", Applied
Economics. doi:10.1080/00036846.2011.613782

Rules (meta.json "rules"):
1. Instruments: SPY, QQQ, DIA. Each gets an independent sleeve with a maximum
   absolute weight of 1/3.
2. On each session, compute for each ETF the daily simple returns over the last
   250 sessions (the decision day included).
3. Compute the lag-1 sample autocorrelation rho of these 250 returns (demeaned
   within the window).
4. Significance test: the signal is active if |rho| > 1.96/sqrt(250), about
   0.124. Otherwise the sleeve is flat (weight 0).
5. If active, the sleeve's weight is sign(rho) * sign(today's return) * (1/3),
   so it goes long after an up day when rho > 0, short after a down day when
   rho > 0, and the opposite when rho < 0. A zero return gives weight 0.
6. Weights are recomputed every session and executed at the next close.
   Uninvested capital stays in cash with no interest. Gross exposure is at most 1.
7. The strategy is expected to be flat in a substantial share of sessions, when
   autocorrelation is insignificant.

Implementation notes
* 250 returns need 251 closes; the last 251 rows of the window are used.
  A sleeve without 251 valid closes gets weight 0.
* rho = sum_{t=2..n} (r_t - m)(r_{t-1} - m) / sum_{t=1..n} (r_t - m)^2, with m
  the mean of the 250 returns (the standard sample autocorrelation).
* "Today's return" is the decision day's close-to-close return (the last of the
  250 returns).
* Weights are returned every session as the rules say (so sleeves are reset to
  exactly +/-1/3 or 0 daily, including small drift trades).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 250
Z_CRIT = 1.96
SLEEVE = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["SPY", "QQQ", "DIA"]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        threshold = Z_CRIT / math.sqrt(WINDOW)
        out: dict[str, float] = {}
        for t in self.universe:
            out[t] = 0.0
            if t not in prices.columns:
                continue
            closes = prices[t].to_numpy(dtype=float)[-(WINDOW + 1):]
            if len(closes) < WINDOW + 1 or not np.all(np.isfinite(closes)) or np.any(closes <= 0):
                continue
            r = closes[1:] / closes[:-1] - 1.0
            d = r - r.mean()
            denom = float(np.sum(d * d))
            if denom <= 0.0:
                continue
            rho = float(np.sum(d[1:] * d[:-1])) / denom
            if not math.isfinite(rho) or abs(rho) <= threshold:
                continue
            last = float(r[-1])
            if last == 0.0:
                continue
            out[t] = float(np.sign(rho) * np.sign(last) * SLEEVE)
        return out
