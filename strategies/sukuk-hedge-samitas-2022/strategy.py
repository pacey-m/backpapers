"""Sukuk hedged with emerging-market government bonds.

Paper: Samitas, A., Papathanasiou, S. and Koutsokostas, D. (2022), "The
connectedness between Sukuk and conventional bond markets and the implications
for investors", International Journal of Islamic and Middle Eastern Finance and
Management. doi:10.1108/imefm-04-2020-0161

Rules (meta.json "rules"):
1. At the last session of each week, compute daily simple returns of SPSK and
   EMLC from adjusted closes, using only dates on which both have a price, up to
   and including the decision date.
2. Estimate the variance of EMLC returns and the covariance of SPSK with EMLC
   returns as exponentially weighted averages with decay 0.96 per session (the
   weight of a return k sessions old is proportional to 0.96^k, weights
   normalised to sum to 1), without subtracting a mean, over at most the latest
   500 returns.
3. Require at least 60 joint daily returns; before that, hold no position.
4. Hedge ratio h = covariance(SPSK, EMLC) / variance(EMLC), limited to the range
   -1 to +1. If the variance is zero or not a number, hold no position.
5. Set the weight of SPSK to +1.0 (100% of NAV long) and the weight of EMLC to
   -h (short when h is positive, long when h is negative).
6. Keep these target weights until the next weekly decision.

Implementation notes
* Dates missing either price are dropped before returns are computed, so a
  return after a dropped date spans the gap. The age k of a return counts joint
  returns (0 for the latest one).
* lookback = 501 rows gives the 500 returns of rule 2. The engine starts a
  backtest only once every instrument fills the lookback, so with SPSK launched
  at the end of 2019 reporting should begin around the end of 2021, later than
  the 2020 start mentioned in meta.json's deviations.
* The engine's forced initial decision, which need not be a week-end, applies
  the same rules.
* "Keep these target weights" means no trading between weekly decisions; the
  holdings drift with prices until then.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ASSET = "SPSK"
HEDGE = "EMLC"
DECAY = 0.96
MAX_RETURNS = 500
MIN_RETURNS = 60
MAX_HEDGE = 1.0


class Strategy(BaseStrategy):
    universe = ["SPSK", "EMLC"]
    rebalance = "W"
    lookback = MAX_RETURNS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {ASSET: 0.0, HEDGE: 0.0}
        joint = prices[[ASSET, HEDGE]].dropna()
        returns = joint.pct_change().iloc[1:].iloc[-MAX_RETURNS:]
        count = len(returns)
        if count < MIN_RETURNS:
            return flat

        ages = np.arange(count - 1, -1, -1)
        decay = DECAY ** ages
        decay = decay / decay.sum()
        asset = returns[ASSET].to_numpy()
        hedge = returns[HEDGE].to_numpy()
        variance = float(np.sum(decay * hedge * hedge))
        covariance = float(np.sum(decay * asset * hedge))
        if not math.isfinite(variance) or variance <= 0.0:
            return flat

        ratio = covariance / variance
        if not math.isfinite(ratio):
            return flat
        ratio = max(-MAX_HEDGE, min(MAX_HEDGE, ratio))
        return {ASSET: 1.0, HEDGE: -ratio}
