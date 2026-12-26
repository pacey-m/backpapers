"""Price-based value timing across futures markets.

Paper: Lee, W. (2017), "Practical Applications of Factors Timing Factors",
Practical Applications 5(3). doi:10.3905/pa.5.3.245
(Implemented from the abstract only; the signal details are assumptions listed
in meta.json.)

Rules (meta.json "rules"):
1. Universe: the ten futures ES=F, ZN=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F,
   6E=F and 6J=F, using the engine's back-adjusted daily prices.
2. Decide on the last session of each month, using data up to and including
   that session.
3. For each future, take its most recent 630 valid (positive, non-missing)
   daily prices up to the decision date, including that date's price, and
   compute their natural logarithms.
4. The value gap is the latest log price minus the simple average of those 630
   log prices.
5. If the gap is below zero (cheap), hold the future long with a notional
   weight of +10% of NAV. If it is above zero (expensive), hold it short with a
   weight of -10% of NAV. If it is exactly zero, hold nothing in it.
6. A future with fewer than 630 valid prices gets a weight of zero. The other
   weights are not scaled up.
7. Gross exposure is therefore at most 100% of NAV. Net exposure varies from
   -100% to +100% with the number of cheap and expensive markets. There is no
   volatility scaling, stop-loss or other filter.

Implementation notes
* Each column is treated separately: missing and non-positive values are
  dropped (no forward-filling) before the last 630 observations are taken.
* If a future has no valid price on the decision date itself, its most recent
  valid price stands in as the latest one.
* lookback = 700 sessions leaves room for gaps while still finding 630 valid
  prices.
* All ten tickers are returned on every decision, so positions are reset to
  their target weights each month.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 630
POSITION = 0.10


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "ZN=F", "CL=F", "NG=F", "GC=F",
        "HG=F", "ZC=F", "ZS=F", "6E=F", "6J=F",
    ]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target: dict[str, float] = {}
        for ticker in self.universe:
            series = prices[ticker]
            valid = series[series > 0].iloc[-WINDOW:]
            if len(valid) < WINDOW:
                target[ticker] = 0.0
                continue
            logs = np.log(valid.to_numpy(dtype=float))
            gap = float(logs[-1] - logs.mean())
            if gap < 0.0:
                target[ticker] = POSITION
            elif gap > 0.0:
                target[ticker] = -POSITION
            else:
                target[ticker] = 0.0
        return target
