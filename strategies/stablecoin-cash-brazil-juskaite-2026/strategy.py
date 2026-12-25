"""Brazil equity portfolio with a stablecoin-like cash slice.

Paper: Juskaite, L. and Tamosiuniene, R. (2026), "Investigation of the Impact
of Stablecoins as Cash Equivalent Instruments in Brazil Stocks' Portfolios",
Intellectual Economics. doi:10.13165/ie-26-20-2-01

Rules (meta.json "rules"):
1. Universe: EWZ only.
2. On the last session of each month, set the target weight of EWZ to 0.80
   of NAV.
3. The remaining 0.20 of NAV stays in cash with no return, standing in for the
   stablecoin slice, which earns about nothing.
4. No shorting, no leverage, and no signal or timing. The strategy is always
   invested at 80%.

Implementation notes
* rebalance = "M": the engine calls weights on each month-end (plus one forced
  initial decision), and the strategy returns EWZ = 0.80 every time, so the
  drifted position is reset to 80% monthly. The 20% remainder is engine cash.
* No signal is computed, so a short lookback suffices.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

EQUITY_WEIGHT = 0.80


class Strategy(BaseStrategy):
    universe = ["EWZ"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {"EWZ": EQUITY_WEIGHT}
