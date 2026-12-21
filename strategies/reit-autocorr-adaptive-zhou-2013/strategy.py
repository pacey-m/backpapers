"""Adaptive REIT autocorrelation rule.

Paper: Zhou, J. and Lee, J. M. (2013), "Adaptive market hypothesis: evidence
from the REIT market", Applied Financial Economics.
doi:10.1080/09603107.2013.844326

Rules (meta.json "rules"):
1. Decide on the last session of each week, using weekly closes of VNQ (the
   last session close of each week).
2. Compute simple weekly returns. Take the last 104 weekly returns including
   the current week and estimate the first-order autocorrelation rho between
   r_t and r_{t-1} over that window (Pearson correlation of the 103 pairs).
3. Significance threshold: 1.96/sqrt(104), about 0.192.
4. If rho > threshold, set the VNQ weight to +1 if the latest weekly return is
   positive and -1 if it is negative.
5. If rho < -threshold, set the VNQ weight to -1 if the latest weekly return is
   positive and +1 if it is negative.
6. If |rho| <= threshold, or the latest return is exactly 0, hold cash
   (weight 0).
7. Hold the weight until the next weekly decision. Gross exposure is at most 1.
   The strategy is expected to be flat a large part of the time, since the
   threshold is often not met.

Implementation notes
* Weekly closes are the last close of each calendar week (Monday-Sunday) in the
  window. The decision date's close is the last row, so it is the current
  week's close. (The engine's one forced initial decision, two sessions before
  OOS_START, is not a week-end; there the latest close stands in for it.)
* lookback = 700 sessions (about 140 weeks) comfortably holds the 105 weekly
  closes needed for 104 returns. With fewer than 105 weekly closes, or if the
  correlation is undefined (zero variance), the strategy holds cash.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "VNQ"
N_RETURNS = 104
THRESHOLD = 1.96 / math.sqrt(N_RETURNS)


class Strategy(BaseStrategy):
    universe = ["VNQ"]
    rebalance = "W"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].dropna()
        weekly = close.groupby(close.index.to_period("W")).last()
        if len(weekly) < N_RETURNS + 1:
            return {TICKER: 0.0}

        rets = weekly.pct_change().iloc[-N_RETURNS:].to_numpy(dtype=float)
        if not np.all(np.isfinite(rets)):
            return {TICKER: 0.0}

        x, y = rets[1:], rets[:-1]
        if np.std(x) == 0.0 or np.std(y) == 0.0:
            return {TICKER: 0.0}
        rho = float(np.corrcoef(x, y)[0, 1])
        if not math.isfinite(rho):
            return {TICKER: 0.0}

        last = float(rets[-1])
        if last == 0.0 or abs(rho) <= THRESHOLD:
            return {TICKER: 0.0}

        direction = 1.0 if last > 0.0 else -1.0
        if rho > THRESHOLD:
            return {TICKER: direction}
        return {TICKER: -direction}
