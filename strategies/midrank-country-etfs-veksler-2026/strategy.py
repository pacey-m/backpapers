"""Middle-ranked country ETFs against the basket (semiannual).

Paper: Veksler, V., Puppala, S. and Pinsky, E. (2026), "Avoid the Winners?
Momentum and Reversal Among Single-Market Equity ETFs", International Journal of
Financial Studies 14(12), 345. doi:10.3390/ijfs14120345

Rules (meta.json "rules"):
1. The universe is fixed at fifteen country ETFs: ARGT, EWA, EWC, EWG, EWJ, EWL,
   EWP, EWS, EWT, EWU, EWW, EWY, EWZ, INDA and MCHI.
2. Rank and rebalance only on the last trading session of June and of December.
   At every other month-end, make no change to the positions.
3. On each rebalance date, compute each ETF's total return over the half-year
   just ended: its adjusted close on that date divided by its adjusted close on
   the last session of the previous half-year (end of December or end of June),
   minus 1. No days are skipped.
4. Rank the fifteen ETFs by that return from highest (rank 1) to lowest
   (rank 15). The Median group is ranks 6 to 10. Ties are broken alphabetically
   by ticker (our choice).
5. Long leg: put +20% of NAV in each of the five Median ETFs, 100% of NAV in
   total.
6. Short leg: put -1/15 of NAV in every one of the fifteen ETFs, including the
   Median ones, 100% of NAV in total.
7. Trade the sum of the two legs: each Median ETF has a net weight of +2/15 and
   each of the other ten a net weight of -1/15 (net exposure zero, gross
   exposure 4/3). There is no further scaling, filter or stop.
8. Hold the positions for six months, letting the weights drift with prices,
   until the next June or December rebalance.

Implementation notes
* The half-year closes are the last available close in each June and December of
  the window.
* If no position is held on a date that is not a June or December month-end (the
  forced first decision of the backtest), the portfolio is formed from the
  ranking at the most recent June or December month-end, using only the closes up
  to that date. The current, unfinished month is never used as a formation date.
* If any ETF lacks either of its two prices, nothing is changed.
* lookback = 280 sessions reaches back to the start of the previous half-year
  ranking (at most about 12 months before the decision date).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = [6, 12]
MEDIAN_FIRST_RANK = 6
MEDIAN_LAST_RANK = 10
LONG_WEIGHT = 0.20
SHORT_WEIGHT = -1.0 / 15.0


class Strategy(BaseStrategy):
    universe = [
        "ARGT", "EWA", "EWC", "EWG", "EWJ", "EWL", "EWP", "EWS",
        "EWT", "EWU", "EWW", "EWY", "EWZ", "INDA", "MCHI",
    ]
    rebalance = "M"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        is_formation = ctx.is_month_end and ctx.date.month in FORMATION_MONTHS
        if not is_formation and ctx.holdings:
            return None

        month_end = prices.groupby(prices.index.to_period("M")).last()
        half_end = month_end[month_end.index.month.isin(FORMATION_MONTHS)]
        if not is_formation:
            half_end = half_end[half_end.index < ctx.date.to_period("M")]
        if len(half_end) < 2:
            return None

        start = half_end.iloc[-2][self.universe]
        end = half_end.iloc[-1][self.universe]
        if start.isna().any() or end.isna().any():
            return None

        returns = end / start - 1.0
        ranked = sorted(self.universe, key=lambda t: (-float(returns[t]), t))
        median = set(ranked[MEDIAN_FIRST_RANK - 1:MEDIAN_LAST_RANK])
        return {t: SHORT_WEIGHT + (LONG_WEIGHT if t in median else 0.0) for t in self.universe}
