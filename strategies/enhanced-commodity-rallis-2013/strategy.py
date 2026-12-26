"""Term structure and momentum tilts on a commodity index (long-short spread).

Paper: Rallis, G., Miffre, J. and Fuertes, A.-M. (2013), "Strategic and Tactical
Roles of Enhanced Commodity Indices", Journal of Futures Markets 33(10),
965-992. doi:10.1002/fut.21571

Rules (meta.json "rules"):
1. At the last session of each month, take the 21 commodity futures. A market is
   eligible if it has a roll yield on that date and at least 15 daily returns
   within the calendar month just ending. Let N be the number of eligible
   markets. If N is below 10, hold nothing.
2. Each eligible market has a base weight of 1/N. This equal-weighted basket
   stands in for the traditional commodity index.
3. Term-structure signal: the annualised roll yield of each market on the
   decision date (positive means backwardation). Compute the cross-sectional
   median. Markets strictly above the median form the upper group. Markets at or
   below it form the lower group, with m members.
4. Momentum signal: the arithmetic mean of each market's daily returns over the
   sessions of the calendar month just ending.
5. Lower group: rank its members by momentum with position 1 for the worst and m
   for the best. The total weight removed is 50% of the group's combined base
   weight (0.5 x m / N). The member in position k has its active weight set to
   minus that total times (m + 1 - k) / (m(m + 1)/2), so the worst performer is
   cut the most.
6. Upper group (N - m members): rank by momentum with position 1 for the best and
   N - m for the worst. The member in position k has its active weight set to
   plus the total removed from the lower group times
   (N - m + 1 - k) / ((N - m)(N - m + 1)/2), so the best performer gains the most.
7. The portfolio holds only these active weights (tilted basket minus base
   basket). They sum to zero, with about 25% of NAV in notional long and 25%
   short. Do not add the base basket and do not rescale.
8. Ineligible markets have zero weight. Hold the weights until the next
   month-end decision.

Implementation notes
* The roll yield is ctx.carry; a missing or non-finite value makes the market
  ineligible. The median is taken over eligible markets only.
* Daily returns are price / previous price - 1 on the back-adjusted series, with
  no forward-filling. Only returns dated in the decision date's calendar month
  count. (The engine's forced initial decision may not be a month-end; the
  month's returns up to that date are used.)
* Momentum ties: in both groups, the market listed earlier in the instruments
  list takes the lower position number.
* If the upper group is empty (no roll yield above the median), hold nothing.
* lookback = 40 sessions covers any calendar month plus the prior close.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_RETURNS = 15
MIN_MARKETS = 10
REMOVED_FRACTION = 0.5


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "M"
    lookback = 40

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}

        returns = prices / prices.shift(1) - 1.0
        in_month = (prices.index.year == ctx.date.year) & (prices.index.month == ctx.date.month)
        month_returns = returns.loc[in_month]

        roll_yield: dict[str, float] = {}
        momentum: dict[str, float] = {}
        for ticker in self.universe:
            carry = ctx.carry.get(ticker)
            if carry is None or not np.isfinite(carry):
                continue
            values = month_returns[ticker].to_numpy(dtype=float)
            values = values[np.isfinite(values)]
            if len(values) < MIN_RETURNS:
                continue
            roll_yield[ticker] = float(carry)
            momentum[ticker] = float(values.mean())

        n_markets = len(roll_yield)
        if n_markets < MIN_MARKETS:
            return target

        median = float(np.median(list(roll_yield.values())))
        # sorted() is stable and the inputs follow universe order, which breaks ties.
        lower = sorted(
            (t for t in roll_yield if roll_yield[t] <= median),
            key=lambda t: momentum[t],
        )  # worst first
        upper = sorted(
            (t for t in roll_yield if roll_yield[t] > median),
            key=lambda t: -momentum[t],
        )  # best first
        if not upper:
            return target

        m = len(lower)
        n_upper = len(upper)
        total = REMOVED_FRACTION * m / n_markets

        for k, ticker in enumerate(lower, start=1):
            target[ticker] = -total * (m + 1 - k) / (m * (m + 1) / 2)
        for k, ticker in enumerate(upper, start=1):
            target[ticker] = total * (n_upper + 1 - k) / (n_upper * (n_upper + 1) / 2)

        return target
