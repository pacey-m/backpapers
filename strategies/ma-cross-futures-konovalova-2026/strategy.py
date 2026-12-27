"""20/50-day moving-average crossover on non-currency futures.

Paper: Коновалова, М. Е., Кузьмина, О. Ю., Лоторева, Н. Н., Кшнякина, М. С. and
Слесаренко, Е. В. (2026), "Evaluating the Effectiveness of Speculative
Strategies Used by Retail Investors in the Forex Market", Economics and
Innovation Management, 66-75. doi:10.26730/2587-5574-2026-4-66-75

Rules (meta.json "rules"):
1. The universe is ES=F, ZN=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F and LE=F. The
   strategy is evaluated at every daily close.
2. For each market, compute the simple average of the last 20 daily closes
   (including today's) and the simple average of the last 50 daily closes
   (including today's), using the back-adjusted front-contract price series.
3. The market's direction is long (+1) if the 20-day average is above the 50-day
   average, short (-1) if it is below, and flat (0) if they are equal or fewer
   than 50 closes are available.
4. The target weight of each market is its direction times 1/9 of NAV in
   notional terms, so gross exposure is at most 1.0. The share of a flat market
   is not reallocated to the others.
5. If every market's direction matches the sign of the position currently held,
   return 'no change'. If any market's direction differs (including at the first
   decision), reset all nine markets to their target weights.
6. There are no stop-losses, profit targets or volatility scaling. A position is
   held until the averages cross the other way, and trades execute at the next
   session's close.

Implementation notes
* Each market's averages use its own non-missing closes (NaNs are dropped per
  column before taking the last 20 and 50).
* The averages count as equal only on exact equality.
* The held direction is the sign of ctx.holdings, with no position counted as 0.
  If at the first decision every direction is 0, "no change" leaves the
  portfolio flat, which equals the target.
* lookback = 60 sessions covers the 50-day average with a small margin.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FAST_DAYS = 20
SLOW_DAYS = 50
SLICE = 1.0 / 9.0


class Strategy(BaseStrategy):
    universe = ["ES=F", "ZN=F", "CL=F", "NG=F", "GC=F", "HG=F", "ZC=F", "ZS=F", "LE=F"]
    rebalance = "D"
    lookback = 60

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        directions: dict[str, float] = {}
        for ticker in self.universe:
            closes = prices[ticker].dropna()
            if len(closes) < SLOW_DAYS:
                directions[ticker] = 0.0
                continue
            fast = float(closes.iloc[-FAST_DAYS:].mean())
            slow = float(closes.iloc[-SLOW_DAYS:].mean())
            directions[ticker] = float(np.sign(fast - slow))

        unchanged = all(
            directions[ticker] == float(np.sign(ctx.holdings.get(ticker, 0.0)))
            for ticker in self.universe
        )
        if unchanged:
            return None
        return {ticker: directions[ticker] * SLICE for ticker in self.universe}
