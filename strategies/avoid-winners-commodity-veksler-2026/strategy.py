"""Avoid the Winners in commodity futures (annual).

Paper: Veksler, V., Puppala, S. and Pinsky, E. (2026), "Avoid the Winners?
Momentum and Reversal Among Single-Market Equity ETFs", International Journal of
Financial Studies 14, 345. doi:10.3390/ijfs14120345

Rules (meta.json "rules"):
1. Universe: the fifteen commodity futures CL=F, NG=F, GC=F, SI=F, HG=F, PL=F,
   ZC=F, ZS=F, ZW=F, KT=F, YO=F, CJ=F, TT=F, LE=F and HE=F (our choice of market
   and contracts, applying the authors' fifteen-asset rule unchanged).
2. Ranking and trading happen once a year, on the last session of December. In
   all other months the positions are left unchanged and drift with prices.
3. Formation return of each future: its back-adjusted close on the last session
   of the year just ending divided by its close on the last session of the
   previous year, minus 1.
4. Rank the fifteen futures by formation return in descending order. The five
   highest are the Winners.
5. Short leg: the Winners in equal weights, -20% of NAV each.
6. Long leg: all fifteen futures, Winners included, in equal weights, +1/15 of
   NAV each.
7. Net the two legs: each Winner has a target weight of 1/15 - 1/5 = -2/15 and
   each of the other ten +1/15. Net exposure is zero and gross exposure is 4/3
   of NAV. Hold until the next year-end.

Implementation notes
* If nothing is held on a decision date other than the last session of December
  (the first call of a backtest that does not begin at a year-end), the portfolio
  is entered using the ranking of the previous year-end: the last closes of years
  Y-1 and Y-2, where Y is the current year.
* A year-end close is the last available close within that calendar year.
* A future without a positive close at both year-ends is left out of that year's
  ranking and both legs: the long leg is then 1/N over the N eligible futures and
  the Winners are still the top five at -1/5 each. With fewer than five eligible
  futures nothing is held.
* Ties are broken by the order of the instruments list.
* lookback = 530 sessions reaches the year-end two years back from any date.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WINNERS = 5
RANKING_MONTH = 12


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "NG=F", "GC=F", "SI=F", "HG=F", "PL=F", "ZC=F", "ZS=F",
        "ZW=F", "KT=F", "YO=F", "CJ=F", "TT=F", "LE=F", "HE=F",
    ]
    rebalance = "M"
    lookback = 530

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if ctx.is_month_end and ctx.date.month == RANKING_MONTH:
            formation_year = ctx.date.year
        elif not ctx.holdings:
            formation_year = ctx.date.year - 1
        else:
            return None

        year_end = prices.groupby(prices.index.year).last()
        if formation_year not in year_end.index or formation_year - 1 not in year_end.index:
            return {}
        end = year_end.loc[formation_year]
        start = year_end.loc[formation_year - 1]

        # NaN closes fail both comparisons, so those futures are not eligible.
        returns = {
            t: float(end[t] / start[t] - 1.0)
            for t in self.universe
            if end[t] > 0.0 and start[t] > 0.0
        }
        if len(returns) < WINNERS:
            return {}

        # sorted() is stable, so ties keep the order of the universe.
        ranked = sorted(returns, key=lambda t: -returns[t])
        winners = set(ranked[:WINNERS])
        long_weight = 1.0 / len(returns)
        short_weight = 1.0 / WINNERS
        return {
            t: long_weight - short_weight if t in winners else long_weight
            for t in returns
        }
