"""T-bill rate innovation value-vs-growth tilt.

Paper: Maio, P. F. and Santa-Clara, P. (2017), "Short-Term Interest Rates and
Stock Market Anomalies", Journal of Financial and Quantitative Analysis.
doi:10.1017/s002210901700028x

Rules (meta.json "rules"):
1. Decide at each month-end. Take the month-end close of ^IRX (13-week T-bill
   yield, in percent) for each month.
2. Compute the monthly change in ^IRX: d_t = IRX_t - IRX_{t-1}.
3. Compute the innovation as d_t minus the average of d over the previous 12
   months (months t-12 to t-1, excluding t). This is a simple proxy for the
   unexpected change.
4. If the innovation is greater than 0, set weights IWD = +0.5 and IWF = -0.5
   (long value, short growth).
5. If the innovation is less than 0, set IWD = -0.5 and IWF = +0.5.
6. If the innovation is exactly 0 or there are fewer than 13 months of ^IRX
   history, hold no position (all weights 0). ^IRX always has weight 0.
7. The strategy is always either long-short or flat; it is never net long the
   market.

Implementation notes
* Month-end closes are the last close of each calendar month in the window,
  after forward-filling any missing ^IRX values. The decision date's close is
  the last row, so it is the current month-end value. (The engine's one forced
  initial decision, two sessions before OOS_START, is not a month-end; there
  the latest close stands in for it.)
* The innovation needs d_t plus the 12 changes before it, i.e. 13 monthly
  changes = 14 month-end levels (IRX_{t-13} .. IRX_t). "Fewer than 13 months of
  history" is read as fewer than these 13 monthly changes; then the strategy is
  flat. Any NaN in the computation also gives a flat position.
* lookback = 320 sessions (about 15 months) always holds at least 14 month-ends.
* ^IRX is a signal only and is never traded. Gross exposure is 1.0 when
  invested.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

RATE = "^IRX"
VALUE = "IWD"
GROWTH = "IWF"
MEAN_MONTHS = 12
LEG = 0.5


class Strategy(BaseStrategy):
    universe = ["IWD", "IWF", "^IRX"]
    rebalance = "M"
    lookback = 320

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {VALUE: 0.0, GROWTH: 0.0, RATE: 0.0}

        irx = prices[RATE].ffill()
        month_end = irx.groupby(irx.index.to_period("M")).last()
        changes = month_end.diff().dropna()
        if len(changes) < MEAN_MONTHS + 1:
            return flat

        d_t = float(changes.iloc[-1])
        prior_mean = float(changes.iloc[-(MEAN_MONTHS + 1):-1].mean())
        innovation = d_t - prior_mean
        if not math.isfinite(innovation) or innovation == 0.0:
            return flat

        if innovation > 0.0:
            return {VALUE: LEG, GROWTH: -LEG, RATE: 0.0}
        return {VALUE: -LEG, GROWTH: LEG, RATE: 0.0}
