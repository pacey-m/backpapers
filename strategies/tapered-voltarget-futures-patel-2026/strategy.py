"""Tapered volatility targeting on bond, commodity and currency futures.

Paper: Patel, Z. (2026), "When a shock leaves the window: Trading less at the
same signal age", Zenodo (preprint). doi:10.5281/zenodo.25791664
(The paper studies equity markets only; these five futures are an extension.)

Rules (meta.json "rules"):
1. The portfolio has five equal slices of 20% of NAV, one each for ZN=F, GC=F,
   CL=F, ZC=F and 6E=F, all long only (our choice of markets and equal slices;
   the paper applies the rule to equity markets only).
2. For each future, take daily simple returns x from its back-adjusted closes
   and treat them as excess returns. Its annual variance V is 252 times the
   weighted sum of x squared over the latest 27 returns, with no mean
   subtracted; age 0 is the return ending on the decision date and age 26 is
   the oldest.
3. The weights are the same for all markets. For k from 1 to 27,
   d(k) = max(0, a*k + b*k^2 - c), with a = 34269/6510868, b = -119/930124 and
   c = 869/17887 (d is positive only for k = 14 to 27). The weight on age i is
   the sum of d(k) for all k greater than i. Ages 0 to 13 therefore each get
   weight c, later ages taper to a small weight at age 26, and the weights sum
   to 1.
4. The target weight of each future is 0.20 * min(1, 0.10 / sqrt(V)), using that
   future's own V; if V is zero the ratio is taken as 1. The unused part of a
   slice stays in cash and is not given to other markets. Every market always
   keeps a long position, so the strategy is never fully out.
5. Recompute all targets every session using returns through that day's close,
   and trade to them at the next session's close, with no trading band.

Implementation notes
* The age weights are computed once from the exact fractions and are not
  renormalised.
* Each market's returns are computed on its own non-missing prices, and its
  latest 27 returns are used. "Age 0" is the latest of these, which is the
  return ending on the decision date when that market has a price that day.
* A market with fewer than 27 returns (or a variance that cannot be computed)
  gets weight 0.
* All five targets are returned on every session, so positions are reset to
  target each day.
* lookback = 40 sessions: 28 prices give the 27 returns, with some spare rows
  in case a market has missing prices.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.20
TARGET_VOL = 0.10
ANNUALISATION = 252.0
WINDOW = 27

A = 34269 / 6510868
B = -119 / 930124
C = 869 / 17887

_K = np.arange(1, WINDOW + 1, dtype=float)
_D = np.maximum(0.0, A * _K + B * _K ** 2 - C)
# Element i is the weight on age i: the sum of d(k) over all k > i.
AGE_WEIGHTS = np.cumsum(_D[::-1])[::-1]


class Strategy(BaseStrategy):
    universe = ["ZN=F", "GC=F", "CL=F", "ZC=F", "6E=F"]
    rebalance = "D"
    lookback = 40

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {ticker: self._target(prices[ticker]) for ticker in self.universe}

    def _target(self, closes: pd.Series) -> float:
        returns = closes.dropna().pct_change().iloc[1:]
        if len(returns) < WINDOW:
            return 0.0
        # Newest first, so that position i holds the return of age i.
        x = returns.to_numpy(dtype=float)[-WINDOW:][::-1]
        variance = ANNUALISATION * float(np.sum(AGE_WEIGHTS * x ** 2))
        if not math.isfinite(variance):
            return 0.0
        if variance <= 0.0:
            return SLICE
        return SLICE * min(1.0, TARGET_VOL / math.sqrt(variance))
