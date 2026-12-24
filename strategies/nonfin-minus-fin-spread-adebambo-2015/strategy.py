"""Nonfinancial minus financial sector spread.

Paper: Adebambo, B. N., Brockman, P. and Yan, X. S. (2015), "Anticipating the
2007-2008 Financial Crisis: Who Knew What and When Did They Know It?",
Journal of Financial and Quantitative Analysis. doi:10.1017/s0022109015000381

Rules (meta.json "rules"):
1. At each month-end, set target weights: +6.25% in each of XLB, XLE, XLI, XLK,
   XLP, XLU, XLV and XLY (total +50%), and -50% in XLF.
2. Gross exposure is 100% and net exposure is zero. No signal or timing filter
   is applied: the position is held at all times and rebalanced to these
   weights each month-end.
3. Trades execute at the next session's close.

Implementation notes
* The weights are constant, so ``prices`` is not used. The engine calls
  ``weights`` at each month-end (rebalance = "M") and executes at the next
  session's close (EXEC_LAG), which is rule 3.
* The engine's forced first decision (not a month-end) sets the same weights,
  so the spread is in place when reporting starts.
* lookback is minimal (the signal needs no history).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONGS = ["XLB", "XLE", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
SHORT = "XLF"
LONG_WEIGHT = 0.0625
SHORT_WEIGHT = -0.50


class Strategy(BaseStrategy):
    universe = ["XLB", "XLE", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY", "XLF"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: LONG_WEIGHT for t in LONGS}
        target[SHORT] = SHORT_WEIGHT
        return target
