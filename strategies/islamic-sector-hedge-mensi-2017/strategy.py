"""Shariah-screened equities hedged with conventional sectors.

Paper: Mensi, W., Hammoudeh, S. M., Sensoy, A. and Yoon, S.-M. (2017),
"Analysing dynamic linkages and hedging strategies between Islamic and
conventional sector equity indexes", Applied Economics.
doi:10.1080/00036846.2016.1240349

Rules (meta.json "rules"):
1. Rebalance on the last session of each week, using adjusted daily closes up to
   and including that day.
2. Compute daily simple returns for HLAL and for the ten sector ETFs XLE, XLB,
   XLI, XLY, XLP, XLV, XLF, XLK, VOX and XLU, using the most recent 126 daily
   returns. If HLAL or any sector ETF has fewer than 126 returns, hold nothing.
3. For each sector ETF j, estimate the conditional covariance with HLAL and the
   conditional variance of the sector with exponentially weighted averages
   (decay 0.94 per session) of the cross-products and squares of the raw returns
   (zero mean assumed). The weight of the return k sessions before the decision
   date is proportional to 0.94^k, normalised to sum to 1 over the 126 returns.
4. The hedge ratio of sector j is h_j = covariance(HLAL, j) / variance(j).
   Limit each h_j to the range 0 to 1.5.
5. Target weights: HLAL = +1.0, and each sector ETF j = -h_j / 10. This is an
   equal split of the Islamic position into ten pairs, each hedged with its own
   sector.
6. If the sum of absolute weights is above 2, multiply all weights by 2 divided
   by that sum.
7. Capital not used stays in cash.

Implementation notes
* Returns are computed on common dates: sessions where any of the eleven ETFs
  has no price are dropped first (nothing is forward-filled), so 126 returns
  need 127 complete rows. lookback = 130 leaves a little room for gaps.
* k = 0 is the latest return (the one ending on the decision date).
* With enough history but a missing price on the decision date (HLAL traded
  thinly early on), positions are left unchanged.
* A sector whose variance is zero or not finite gets h_j = 0.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ISLAMIC = "HLAL"
SECTORS = ["XLE", "XLB", "XLI", "XLY", "XLP", "XLV", "XLF", "XLK", "VOX", "XLU"]
RETURNS = 126
DECAY = 0.94
MAX_HEDGE = 1.5
ISLAMIC_WEIGHT = 1.0
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = [ISLAMIC, *SECTORS]
    rebalance = "W"
    lookback = 130

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        complete = prices[self.universe].dropna()
        if len(complete) < RETURNS + 1:
            return {}
        if prices[self.universe].iloc[-1].isna().any():
            return None

        returns = complete.pct_change().iloc[-RETURNS:]
        ages = np.arange(RETURNS - 1, -1, -1)
        decay = DECAY ** ages
        decay = decay / decay.sum()

        islamic = returns[ISLAMIC].to_numpy()
        target = {ISLAMIC: ISLAMIC_WEIGHT}
        for sector in SECTORS:
            other = returns[sector].to_numpy()
            covariance = float(np.sum(decay * islamic * other))
            variance = float(np.sum(decay * other ** 2))
            hedge = 0.0
            if math.isfinite(variance) and variance > 0.0:
                ratio = covariance / variance
                if math.isfinite(ratio):
                    hedge = min(max(ratio, 0.0), MAX_HEDGE)
            target[sector] = -hedge / len(SECTORS)

        gross = sum(abs(weight) for weight in target.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross
            target = {ticker: weight * scale for ticker, weight in target.items()}
        return target
