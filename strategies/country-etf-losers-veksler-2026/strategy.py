"""Middle-ranked country ETFs against the equal-weighted basket.

Paper: Veksler, V., Puppala, S. and Pinsky, E. (2026), "Avoid the Winners?
Momentum and Reversal Among Single-Market Equity ETFs", International Journal of
Financial Studies 14, 345. doi:10.3390/ijfs14120345

Rules (meta.json "rules"):
1. The universe is fixed at fifteen single-country ETFs: ARGT, EWA, EWC, EWG,
   EWJ, EWL, EWP, EWS, EWT, EWU, EWW, EWY, EWZ, INDA and MCHI.
2. Portfolios are formed only on the last trading day of June and the last
   trading day of December. At all other month-ends nothing is changed.
3. On each formation date, compute each ETF's formation return as its adjusted
   close on that date divided by its adjusted close on the previous
   half-year-end (last trading day of June or December), minus 1. Rank all
   fifteen from highest (rank 1) to lowest (rank 15).
4. Long leg: hold the five ETFs ranked 6 to 10, at +1/5 of NAV each.
5. Short leg: short all fifteen ETFs at -1/15 of NAV each, which is the
   equal-weighted portfolio of the universe reset at the same half-yearly dates.
   The net target weight is therefore +2/15 for each of the five middle-ranked
   ETFs and -1/15 for each of the other ten (gross exposure 4/3, net zero).
6. Hold the positions until the next formation date, letting weights drift with
   prices in between.

Implementation notes
* The two legs are netted into one weight per ticker.
* If nothing is held and the date is not a June or December month-end (the
  engine's forced first decision), the portfolio is formed from the two most
  recent completed half-year-ends in the window.
* Equal returns are ranked in alphabetical ticker order.
* An ETF without a price at either formation date is left out: the rest are
  ranked, ranks 6-10 are held long and all ranked ETFs are shorted equally.
  With fewer than 10 ranked ETFs the long leg cannot be filled, so nothing is
  held.
* lookback = 280 sessions covers the two most recent half-year-ends from any
  decision date.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

HALF_YEAR_MONTHS = [6, 12]
FIRST_MIDDLE_RANK = 6
LAST_MIDDLE_RANK = 10
LONG_COUNT = LAST_MIDDLE_RANK - FIRST_MIDDLE_RANK + 1


class Strategy(BaseStrategy):
    universe = [
        "ARGT", "EWA", "EWC", "EWG", "EWJ", "EWL", "EWP", "EWS",
        "EWT", "EWU", "EWW", "EWY", "EWZ", "INDA", "MCHI",
    ]
    rebalance = "M"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        formation_day = ctx.is_month_end and ctx.date.month in HALF_YEAR_MONTHS
        if not formation_day and ctx.holdings:
            return None

        # The row of the last session of each June and December in the window.
        months = prices.index.to_period("M")
        month_end = prices.loc[~months.duplicated(keep="last")]
        half_year = month_end.loc[month_end.index.month.isin(HALF_YEAR_MONTHS)]
        if not ctx.is_month_end:
            # The current month is not over, so it has no half-year-end yet.
            half_year = half_year.loc[half_year.index.to_period("M") < ctx.date.to_period("M")]
        if len(half_year) < 2:
            return None

        returns = half_year.iloc[-1] / half_year.iloc[-2] - 1.0
        available = [t for t in self.universe if math.isfinite(returns[t])]
        if len(available) < LAST_MIDDLE_RANK:
            return {}

        ranked = sorted(available, key=lambda t: (-returns[t], t))
        middle = set(ranked[FIRST_MIDDLE_RANK - 1:LAST_MIDDLE_RANK])
        short_weight = 1.0 / len(ranked)
        return {
            t: (1.0 / LONG_COUNT if t in middle else 0.0) - short_weight
            for t in ranked
        }
