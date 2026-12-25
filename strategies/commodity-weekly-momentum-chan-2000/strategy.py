"""Four-week relative momentum in commodity futures.

Paper: Chan, K., Hameed, A. and Tong, W. H. S. (2000), "Profitability of
Momentum Strategies in the International Equity Markets", Journal of Financial
and Quantitative Analysis 35(2), 153-172. doi:10.2307/2676188
(The paper studies stock indices; applying it to commodities is an extension.)

Rules (meta.json "rules"):
1. Universe: the 23 commodity front-month futures listed in the instruments,
   using the back-adjusted daily settlement prices.
2. Decide on the last session of each week. Take the week-end close of every
   week, meaning the close on the last session of that week.
3. For each market, compute its four-week return: the latest week-end close
   divided by the week-end close four weeks earlier, minus 1. No week is skipped
   between the formation period and trading.
4. A market is eligible only if it has a valid price both on the decision date
   and at the week-end four weeks earlier. Ineligible markets get zero weight.
5. If fewer than 10 markets are eligible, hold no positions.
6. Compute the equal-weighted average of the four-week returns of the eligible
   markets, and each market's deviation from that average (its return minus the
   average).
7. Set each eligible market's weight to its deviation divided by the sum of the
   positive deviations. The long positions then total +100% of NAV and the short
   positions -100% of NAV (gross exposure 200%, net zero). If the sum of positive
   deviations is zero, hold no positions.
8. Hold the weights for one week and recompute them all at the next week-end.
   There are no overlapping portfolios, volatility scaling or position caps.

Implementation notes
* Weeks are calendar weeks ending Friday. A week's close is each market's last
  valid price in that week; nothing is carried across weeks. The latest close is
  the price on the decision date itself.
* "Valid" means present and positive.
* The engine's one forced initial decision is not necessarily a week-end; there
  the decision date's close stands in for the latest week-end close.
* A sum of positive deviations within rounding error of zero counts as zero.
* Weights are shrunk by one part in a billion so that floating-point rounding
  cannot push gross exposure above the 200% limit.
* lookback = 40 sessions covers the five weekly closes needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_WEEKS = 4
MIN_ELIGIBLE = 10
ZERO_TOLERANCE = 1e-12
ROUNDING_GUARD = 1.0 - 1e-9


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "W"
    lookback = 40

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}

        weekly = prices.groupby(prices.index.to_period("W-FRI")).last()
        if len(weekly) <= FORMATION_WEEKS:
            return target

        today = prices.iloc[-1]
        past = weekly.iloc[-1 - FORMATION_WEEKS]
        eligible = today.gt(0) & past.gt(0)
        if int(eligible.sum()) < MIN_ELIGIBLE:
            return target

        returns = today[eligible] / past[eligible] - 1.0
        deviation = returns - returns.mean()
        positive_sum = float(deviation[deviation > 0].sum())
        if positive_sum <= ZERO_TOLERANCE:
            return target

        for ticker, value in deviation.items():
            target[ticker] = float(value) / positive_sum * ROUNDING_GUARD
        return target
