"""Market timing from factor-ETF anomaly spreads.

Paper: Cakici, N., Fieberg, C., Metko, D. and Zaremba, A. (2023), "Do Anomalies
Really Predict Market Returns? New Data and New Evidence", Review of Finance.
doi:10.1093/rof/rfad025

Rules (meta.json "rules"):
1. At each month-end, compute for each of MTUM, USMV, VLUE, QUAL and IWM the
   spread return over the last month: its ETF return minus the SPY return
   (month-end close to month-end close).
2. Composite anomaly signal = the equal-weighted average of these five spread
   returns.
3. If the composite signal is greater than 0, set the SPY weight to 1.0;
   otherwise set it to 0 (cash, no interest).
4. All other instruments have weight 0.
5. The rule is expected to be out of the market roughly 40-50% of the time.

Implementation notes
* Month-end closes are the last close of each calendar month in the window. The
  decision date's close is the last row, so it is the "current month-end close";
  the previous row is the prior month-end. (The engine's one forced initial
  decision, two sessions before OOS_START, is not a month-end; there the latest
  close stands in for the current month-end.)
* Rule 5 is a descriptive expectation, not a trading instruction; nothing is
  coded for it.
* If the signal cannot be computed (missing or non-positive prices), the
  composite is treated as not greater than 0, so SPY weight is 0.
* lookback = 70 sessions always spans at least two month-ends.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = "SPY"
FACTOR_ETFS = ["MTUM", "USMV", "VLUE", "QUAL", "IWM"]
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "MTUM", "USMV", "VLUE", "QUAL", "IWM"]
    rebalance = "M"
    lookback = 70

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < 2:
            return out
        prev = month_end.iloc[-2]
        curr = month_end.iloc[-1]
        if not (prev > 0).all() or curr.isna().any():
            return out
        rets = curr / prev - 1.0
        spreads = [float(rets[t]) - float(rets[TRADED]) for t in FACTOR_ETFS]
        composite = sum(spreads) / len(spreads)
        if math.isfinite(composite) and composite > 0.0:
            out[TRADED] = LONG_WEIGHT
        return out
