"""Momentum among expensive futures markets.

Paper: Asness, C. S. (1997), "The Interaction of Value and Momentum Strategies",
Financial Analysts Journal 53(2), 29-36. doi:10.2469/faj.v53.n2.2069

Rules (meta.json "rules"):
1. Rebalance on the last session of each month. Work with month-end closing
   prices of the back-adjusted futures series, with P(0) the current month-end
   close and P(k) the close k month-ends earlier.
2. A market is eligible if it has all 25 month-end closes P(0) to P(24) and at
   least 252 daily returns up to the decision date. If fewer than 12 markets are
   eligible, hold no positions.
3. For each eligible market compute its volatility: the standard deviation of
   the last 252 daily returns, multiplied by the square root of 252, with a
   floor of 5% a year.
4. Expensiveness score: (P(12) / P(24) - 1) divided by the volatility. This is
   the return from 24 months ago to 12 months ago.
5. Momentum score: (P(1) / P(12) - 1) divided by the volatility. This is the
   12-month momentum with the latest month skipped.
6. The expensive group is the eligible markets whose expensiveness score is
   strictly above the median score of all eligible markets, pooled across asset
   classes.
7. Within the expensive group, rank by momentum score. With N markets in the
   group, let n = max(1, floor(N / 3)). Go long the n markets with the highest
   momentum score and short the n with the lowest.
8. Within each leg, set weights proportional to 1 / volatility (the floored
   value). Scale the long leg to sum to +0.75 of NAV and the short leg to sum to
   -0.75, for gross exposure of 1.5 and zero net notional.
9. All other markets get zero weight. Positions are held unchanged until the
   next month-end.

Implementation notes
* A month-end close is the last available close of each calendar month in the
  window. A month without any close is forward-filled; nothing is filled before
  a market's first price. The decision date's close is P(0). (The engine's one
  forced initial decision is not a month-end; there the latest close stands in.)
* Daily returns are simple percentage changes of each market's non-missing
  closes. The volatility is the sample standard deviation.
* A market is ineligible for the month if a price used in a ratio (including
  the daily returns) is zero or negative, or a score is not finite.
* Ranking ties are broken by the order of the instruments list.
* If the expensive group has fewer than 2 markets (only possible with many tied
  scores), the long and short legs cannot be distinct, so nothing is held.
* lookback = 550 sessions (about 26 months) always contains the 25 month-ends.
* Futures contracts are large, so a small account cannot hold these weights
  exactly.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MONTH_ENDS = 25
SKIP_MONTHS = 1
MOMENTUM_MONTHS = 12
VALUE_MONTHS = 24
VOL_RETURNS = 252
ANNUALISATION = 252
VOL_FLOOR = 0.05
MIN_ELIGIBLE = 12
GROUP_FRACTION = 3
LEG_WEIGHT = 0.75


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "YM=F",
        "ZT=F", "ZF=F", "ZN=F", "ZB=F", "UB=F",
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F", "6M=F", "6N=F",
    ]
    rebalance = "M"
    lookback = 550

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}

        month_end = prices.groupby(prices.index.to_period("M")).last().ffill()
        if len(month_end) < MONTH_ENDS:
            return target
        month_end = month_end.iloc[-MONTH_ENDS:]

        # Dicts are filled in instruments-list order, which breaks ranking ties.
        vol: dict[str, float] = {}
        expensiveness: dict[str, float] = {}
        momentum: dict[str, float] = {}
        for ticker in self.universe:
            closes = month_end[ticker]
            if closes.isna().any():
                continue
            daily = prices[ticker].dropna().iloc[-(VOL_RETURNS + 1):]
            if len(daily) < VOL_RETURNS + 1 or (daily <= 0.0).any():
                continue
            p_skip = float(closes.iloc[-1 - SKIP_MONTHS])
            p_mom = float(closes.iloc[-1 - MOMENTUM_MONTHS])
            p_value = float(closes.iloc[-1 - VALUE_MONTHS])
            if min(p_skip, p_mom, p_value) <= 0.0:
                continue
            sigma = float(daily.pct_change().iloc[1:].std()) * math.sqrt(ANNUALISATION)
            if not math.isfinite(sigma):
                continue
            sigma = max(sigma, VOL_FLOOR)
            value_score = (p_mom / p_value - 1.0) / sigma
            momentum_score = (p_skip / p_mom - 1.0) / sigma
            if not (math.isfinite(value_score) and math.isfinite(momentum_score)):
                continue
            vol[ticker] = sigma
            expensiveness[ticker] = value_score
            momentum[ticker] = momentum_score

        if len(vol) < MIN_ELIGIBLE:
            return target

        median = float(pd.Series(expensiveness).median())
        group = [t for t in expensiveness if expensiveness[t] > median]
        if len(group) < 2:
            return target

        # sorted() is stable, so tied momentum scores keep the list order.
        ranked = sorted(group, key=lambda t: -momentum[t])
        n = max(1, len(ranked) // GROUP_FRACTION)

        for leg, total in ((ranked[:n], LEG_WEIGHT), (ranked[-n:], -LEG_WEIGHT)):
            inverse_sum = sum(1.0 / vol[t] for t in leg)
            for ticker in leg:
                target[ticker] = total * (1.0 / vol[ticker]) / inverse_sum

        return target
