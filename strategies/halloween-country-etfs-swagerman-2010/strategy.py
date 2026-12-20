"""Halloween effect: sell in May across country ETFs.

Paper: Swagerman, D. M. and Novakovic, I. (2010), "Multi-National Evidence On
Calendar Patterns In Stock Returns: An Empirical Case Study On Investment
Strategy And The Halloween Effect", The International Journal of Business and
Finance Research 4(4), 23-42.

Rules (meta.json "rules"):
1. Universe: EWJ, EWG, EWU, EWA, EWC, EWQ, EWP, EWI, EWL, EWH, EWS, EWY, EWT,
   EWZ, EWW, EWD. Decisions are made at each month-end, which is the last NYSE
   session of the month.
2. On the last session of October, November, December, January, February and
   March (that is, when the month just ended is one of those six), set equal
   weights of 1/16 on every ETF that has a price, so the gross exposure is 100%.
3. On the last session of April, May, June, July, August and September, set all
   weights to 0 (100% cash). Cash earns nothing.
4. Trades execute at the next session's close under the engine's standard rule.
5. The strategy is expected to be out of the market about 50% of the time
   (May through October).

Implementation notes
* The season is read from the month of the decision date ctx.date. The engine's
  one forced initial decision (two sessions before OOS_START, in late December)
  is not a month-end; it falls in December, so it invests, as the rule would.
* Rule 2 says "1/16 on every ETF that has a price, so the gross exposure is
  100%". We read this as 1/N over the ETFs with a finite, positive latest close
  (N = 16 whenever all are priced, which the engine guarantees), so gross
  exposure stays at 100% as the rule states.
* Each month-end decision re-sends the target weights, so in-season holdings
  are rebalanced back to equal weight monthly, as the rules specify.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

IN_MARKET_MONTHS = {10, 11, 12, 1, 2, 3}


class Strategy(BaseStrategy):
    universe = [
        "EWJ", "EWG", "EWU", "EWA", "EWC", "EWQ", "EWP", "EWI",
        "EWL", "EWH", "EWS", "EWY", "EWT", "EWZ", "EWW", "EWD",
    ]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.date.month not in IN_MARKET_MONTHS:
            return {t: 0.0 for t in self.universe}
        last = prices.iloc[-1]
        priced = [
            t for t in self.universe
            if t in last.index and math.isfinite(float(last[t])) and float(last[t]) > 0.0
        ]
        if not priced:
            return {t: 0.0 for t in self.universe}
        w = 1.0 / len(priced)
        return {t: (w if t in priced else 0.0) for t in self.universe}
