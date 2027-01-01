"""US size factor proxy: small caps minus large caps (SMB with style ETFs).

Paper: 丁铭扬 (2026), "Post-Publication Decay of Classic Asset-Pricing Factors:
An Updated International Replication through 2026", Zenodo.
doi:10.5281/zenodo.24852975

Rules (meta.json "rules"):
1. Trade the size factor as a dollar-neutral spread of US small-company stocks
   minus US large-company stocks. It is always on, with no timing signal, trend
   filter or volatility scaling.
2. At the last session of each month, set the long leg to +50% of NAV in IWN
   (small value) and +50% in IWO (small growth). The equal split between value
   and growth imitates the style balance of the Fama-French factor (our choice
   of proxy).
3. At the same time, set the short leg to -50% of NAV in IWD (large value) and
   -50% in IWF (large growth), so that long and short are each 100% of NAV (our
   choice of scale and proxy).
4. Hold until the next month-end, then reset all four weights to these targets.

Implementation notes
* The targets are constant, so every decision returns the same four weights.
  This includes the engine's one forced initial decision before the reporting
  start, which is not a month-end: the spread is "always on".
* Gross exposure is exactly 2.0, the engine's limit (0.5 is exact in floating
  point).
* If any of the four prices is missing on the decision date, all four weights
  are zero, so the spread is never one-sided (the rules do not cover this case).
* No price history is needed; lookback = 1 gives the decision date's close.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TARGETS = {"IWN": 0.5, "IWO": 0.5, "IWD": -0.5, "IWF": -0.5}


class Strategy(BaseStrategy):
    universe = ["IWN", "IWO", "IWD", "IWF"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        latest = prices.iloc[-1]
        if any(pd.isna(latest[t]) for t in self.universe):
            return {t: 0.0 for t in self.universe}
        return dict(TARGETS)
