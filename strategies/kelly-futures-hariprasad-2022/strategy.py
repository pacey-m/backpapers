"""Long-short fractional (half) Kelly timing on cross-asset futures.

Paper: Hariprasad, B. and Thomas, S. (2022), "Tactical Asset Allocation in Stock
Indices: A Kelly Criterion-Based Approach", The Journal of Wealth Management.
doi:10.3905/jwm.2022.1.184

Rules (meta.json "rules"):
1. Universe: the front contracts ES=F, ZN=F, CL=F, GC=F, HG=F, ZC=F, ZS=F, LE=F,
   6E=F, 6J=F and 6A=F. Capital is split into 11 equal slices, one per market.
2. Decide on the last session of each month, using only closes up to and
   including that session.
3. For each market, take its last 252 daily simple returns (close divided by the
   previous available close, minus 1) from the back-adjusted settlement prices.
4. Compute the mean m and the sample variance v (one degree of freedom) of those
   daily returns. The full Kelly ratio is f = m / v. No risk-free rate is
   subtracted, because futures returns are already excess returns.
5. Take half Kelly, k = 0.5 * f, and cap it to the range -2 to +2.
6. The market's target weight (notional as a fraction of NAV) is k / 11. A
   positive weight is long and a negative weight is short. Gross exposure
   therefore never exceeds 2.
7. If a market has fewer than 252 daily returns available, or its variance is
   zero or undefined, its weight is 0. Its slice is not given to the other
   markets.
8. Hold the positions until the next month-end rebalance.

Implementation notes
* Returns are computed on each market's own non-missing closes (no forward
  filling), and non-finite returns are dropped before taking the last 252.
* A market with no price on the decision date uses its latest available data.
* lookback = 300 sessions leaves room for missing prices beyond the 253 closes
  needed for 252 returns.
* All 11 weights are returned every time, with 0 for ineligible markets. No
  further leverage scaling or volatility targeting is applied.
* The engine's one forced initial decision is not a month-end; the same rules are
  applied to the closes available on that date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKETS = [
    "ES=F", "ZN=F", "CL=F", "GC=F", "HG=F", "ZC=F",
    "ZS=F", "LE=F", "6E=F", "6J=F", "6A=F",
]
WINDOW = 252
KELLY_FRACTION = 0.5
KELLY_CAP = 2.0


class Strategy(BaseStrategy):
    universe = list(MARKETS)
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        slices = len(self.universe)
        targets: dict[str, float] = {}
        for ticker in self.universe:
            targets[ticker] = 0.0
            closes = prices[ticker].dropna()
            returns = (closes / closes.shift(1) - 1.0).to_numpy(dtype=float)
            returns = returns[np.isfinite(returns)]
            if len(returns) < WINDOW:
                continue
            window = returns[-WINDOW:]
            mean = float(np.mean(window))
            variance = float(np.var(window, ddof=1))
            if not np.isfinite(mean) or not np.isfinite(variance) or variance <= 0.0:
                continue
            kelly = KELLY_FRACTION * mean / variance
            capped = max(-KELLY_CAP, min(KELLY_CAP, kelly))
            targets[ticker] = float(capped / slices)
        return targets
