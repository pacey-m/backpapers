"""Kelly criterion tactical allocation in Indian equity ETFs.

Paper: Hariprasad, B. and Thomas, S. (2022), "Tactical Asset Allocation in Stock
Indices: A Kelly Criterion-Based Approach", The Journal of Wealth Management.
doi:10.3905/jwm.2022.1.184

Rules (meta.json "rules"):
1. Decide on the last session of each month. The portfolio has two slices of 50%
   each: one for INDY and one for SMIN.
2. For each of the two ETFs, take the last 252 daily simple returns up to and
   including the decision date and subtract BIL's daily return on the same day
   to get daily excess returns.
3. Compute m, the arithmetic mean of these 252 excess returns, and v, their
   sample variance.
4. The half-Kelly fraction is f = 0.5 * m / v (daily mean and daily variance, so
   no annualisation is needed).
5. Clip f to the range 0 to 1: no short positions and no leverage.
6. The ETF's target weight is 0.5 * f. BIL's weight is always 0.
7. Whatever is not invested stays in cash and earns nothing. A slice is fully in
   cash when its trailing mean excess return is zero or negative, which is
   expected to happen roughly a quarter to a third of the time.
8. If an ETF or BIL has fewer than 253 closes available, or v is zero, that
   ETF's weight is 0.

Implementation notes
* Each ETF is evaluated on its own, using the dates on which both it and BIL
  have a close. The last 253 such closes give the 252 returns.
* The sample variance uses ddof=1.
* The engine's one forced initial decision, before OOS_START, need not be a
  month-end; the same calculation is applied to the data up to that date.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = ("INDY", "SMIN")
HURDLE = "BIL"
RETURNS = 252
KELLY_FRACTION = 0.5
MAX_F = 1.0
SLICE = 0.5


class Strategy(BaseStrategy):
    universe = ["INDY", "SMIN", "BIL"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}
        for ticker in TRADED:
            pair = prices[[ticker, HURDLE]].dropna()
            if len(pair) < RETURNS + 1:
                continue
            returns = pair.iloc[-(RETURNS + 1):].pct_change().iloc[1:]
            excess = returns[ticker] - returns[HURDLE]
            mean = float(excess.mean())
            variance = float(excess.var(ddof=1))
            if not math.isfinite(mean) or not math.isfinite(variance) or variance <= 0.0:
                continue
            fraction = min(max(KELLY_FRACTION * mean / variance, 0.0), MAX_F)
            target[ticker] = SLICE * fraction
        return target
