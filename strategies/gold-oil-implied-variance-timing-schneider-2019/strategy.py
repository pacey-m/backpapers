"""Implied-variance timing in gold and crude oil.

Paper: Schneider, P. G. and Trojani, F. (2019), "(Almost) Model-Free Recovery",
The Journal of Finance 74(1). doi:10.1111/jofi.12737
(The paper studies equities; applying its timing idea to gold and crude oil is
an extension.)

Rules (meta.json "rules"):
1. The portfolio has two independent slices of 50% each: gold (traded with GLD,
   signal ^GVZ) and crude oil (traded with USO, signal ^OVX). The rule is
   evaluated at the close of the last NYSE session of each month.
2. For each signal index, take its daily closes on NYSE sessions, carrying the
   last available value forward over missing days, and convert each to an
   implied variance: (index close / 100) squared.
3. Compute the median of the implied variance over the last 504 sessions up to
   and including the decision date.
4. If the implied variance on the decision date is strictly above that median,
   set the slice's ETF weight to +0.50. Otherwise set it to 0 and leave that 50%
   in cash, which earns nothing.
5. If fewer than 504 observations of a signal index are available, that slice
   stays in cash.
6. Weights are never negative and there is no leverage or reallocation between
   slices. ^GVZ and ^OVX always have weight 0.
7. Each market is expected to be out of the portfolio roughly half of the time,
   though the share can differ a lot from one period to another.

Implementation notes
* "Observations" are sessions from the signal's first available value in the
  window onward, counting forward-filled days.
* lookback = 530 sessions leaves a small margin before the 504-session window,
  so a missing value on its first day can be filled from an earlier close.
* Rule 7 describes expected behaviour and is not enforced.
* GLD and USO always get an explicit weight (0 or 0.5). The index tickers are
  left out of the result, which gives them weight 0.
* The engine's one forced initial decision is not a month-end; the same rule is
  applied to the data up to that date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SLICES = (("GLD", "^GVZ"), ("USO", "^OVX"))
MEDIAN_WINDOW = 504
SLICE_WEIGHT = 0.50


class Strategy(BaseStrategy):
    universe = ["GLD", "USO", "^GVZ", "^OVX"]
    rebalance = "M"
    lookback = 530

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        result: dict[str, float] = {}
        for etf, signal in SLICES:
            closes = prices[signal].ffill().dropna()
            weight = 0.0
            if len(closes) >= MEDIAN_WINDOW:
                variance = (closes.iloc[-MEDIAN_WINDOW:] / 100.0) ** 2
                if float(variance.iloc[-1]) > float(np.median(variance.to_numpy())):
                    weight = SLICE_WEIGHT
            result[etf] = weight
        return result
