"""Tactical rotation between high-yield and investment-grade credit.

Paper: Fridson, M. S. and Mcleod-Salmon, C. (2011), "Tactical Allocation by
Credit Quality", The Journal of Portfolio Management 38(1).
doi:10.3905/jpm.2011.38.1.069

Rules (meta.json "rules"):
1. Decide on the last trading session of each month, using adjusted daily closes
   of HYG, VCSH and IEI.
2. Compute the ratio R = HYG close / IEI close at the current month-end and at
   the previous month-end. A rise in R is read as a narrowing credit risk
   premium, a fall as a widening one.
3. If R is higher than at the previous month-end, set HYG to +100% and VCSH to
   -100% of NAV (long lower quality, short higher quality).
4. If R is lower than at the previous month-end, set HYG to -100% and VCSH to
   +100% of NAV (long higher quality, short lower quality).
5. If R is exactly unchanged, or either month-end value is missing, hold no
   position.
6. IEI is never traded (weight 0). Hold the weights until the next month-end.

Implementation notes
* A month-end close is the last available close of each calendar month in the
  window. The decision date's month is the current one, so its latest close is
  the "current month-end". (The engine's one forced initial decision is not a
  month-end; there the latest close stands in for it.)
* R is built from adjusted closes, so it reflects distributions as well as price
  changes.
* "Exactly unchanged" is read as exact equality of the two ratios.
* lookback = 50 sessions always reaches back to the previous month-end.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LOW_QUALITY = "HYG"
HIGH_QUALITY = "VCSH"
SIGNAL_TREASURY = "IEI"
LEG = 1.0


class Strategy(BaseStrategy):
    universe = ["HYG", "VCSH", "IEI"]
    rebalance = "M"
    lookback = 50

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {LOW_QUALITY: 0.0, HIGH_QUALITY: 0.0, SIGNAL_TREASURY: 0.0}

        signal = prices[[LOW_QUALITY, SIGNAL_TREASURY]]
        month_end = signal.groupby(signal.index.to_period("M")).last()
        if len(month_end) < 2:
            return flat

        ratio = month_end[LOW_QUALITY] / month_end[SIGNAL_TREASURY]
        previous = float(ratio.iloc[-2])
        current = float(ratio.iloc[-1])
        if not np.isfinite(previous) or not np.isfinite(current):
            return flat

        if current > previous:
            return {LOW_QUALITY: LEG, HIGH_QUALITY: -LEG, SIGNAL_TREASURY: 0.0}
        if current < previous:
            return {LOW_QUALITY: -LEG, HIGH_QUALITY: LEG, SIGNAL_TREASURY: 0.0}
        return flat
