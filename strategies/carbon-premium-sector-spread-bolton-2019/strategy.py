"""Carbon premium: high-emission minus low-emission sector spread.

Paper: Bolton, P. and Kacperczyk, M. T. (2019), "Do Investors Care about
Carbon Risk?", Journal of Financial Economics. doi:10.1016/j.jfineco.2021.05.008

Rules (meta.json "rules"):
1. Universe: long leg = XLE, XLU, XLB; short leg = XLK, XLV, XLY.
2. At each month-end session, set target weights: +1/6 (about 16.7%) in each
   of XLE, XLU and XLB, and -1/6 in each of XLK, XLV and XLY.
3. Gross exposure is 100% and net exposure is zero. Uninvested cash earns
   nothing.
4. The signal is static, with no timing. Weights are reset to target each
   month-end, and the engine executes at the next session's close.

Implementation notes
* rebalance = "M": the engine calls weights on each month-end session (plus one
  forced initial decision before OOS_START, which gets the same static
  targets). Prices are not used.
* lookback = 1: no history is needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_LEG = ["XLE", "XLU", "XLB"]
SHORT_LEG = ["XLK", "XLV", "XLY"]
LEG_WEIGHT = 1.0 / 6.0


class Strategy(BaseStrategy):
    universe = ["XLE", "XLU", "XLB", "XLK", "XLV", "XLY"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: LEG_WEIGHT for t in LONG_LEG}
        target.update({t: -LEG_WEIGHT for t in SHORT_LEG})
        return target
