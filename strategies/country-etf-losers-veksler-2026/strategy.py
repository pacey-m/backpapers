"""Avoid the Winners: country ETFs against last year's leaders.

Paper: Veksler, V., Puppala, S. and Pinsky, E. (2026), "Avoid the Winners?
Momentum and Reversal Among Single-Market Equity ETFs", International Journal
of Financial Studies 14, 345. doi:10.3390/ijfs14120345

Rules (meta.json "rules"):
1. The universe is fixed: ARGT, EWA, EWC, EWG, EWJ, EWL, EWP, EWS, EWT, EWU,
   EWW, EWY, EWZ, INDA and MCHI.
2. Rank and rebalance only at the close of the last trading session of each
   calendar year, which is the annual version of the paper (our choice among its
   five frequencies). At other month-ends make no change.
3. For each ETF, compute the formation return as the adjusted close at this
   year-end divided by the adjusted close at the previous year-end, minus 1. The
   formation window equals the one-year holding period.
4. Sort the fifteen ETFs by formation return from highest to lowest. The five
   highest are the Winners.
5. Set target weights to the equal-weighted basket minus the Winners portfolio
   (the paper's Winners-versus-basket spread with its sign reversed). Each ETF
   gets +1/15, and each Winner also gets -1/5. The ten other ETFs are therefore
   at +1/15 and the five Winners at -2/15, for zero net exposure and gross
   exposure of 4/3.
6. Hold the positions for the whole following year, letting weights drift with
   prices, until the next year-end ranking. If there is no position yet at the
   start of the backtest, take the one implied by the most recent completed
   year-end.

Implementation notes
* The year-end decision is the December month-end. All other calls return None
  while a position is held, so nothing is traded and weights drift.
* With no position (the first call, in any month), the ranking uses the last
  closes of the two most recent completed calendar years.
* A year-end price is the last available adjusted close in that calendar year.
* Exact ties in formation return are broken by ticker, alphabetically.
* If any ETF lacks either year-end price, nothing is changed.
* Orders execute at the close of the session after the ranking (engine lag).
* lookback = 530 sessions reaches back to the year-end two years before any
  decision date.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

N_WINNERS = 5


class Strategy(BaseStrategy):
    universe = [
        "ARGT", "EWA", "EWC", "EWG", "EWJ", "EWL", "EWP", "EWS",
        "EWT", "EWU", "EWW", "EWY", "EWZ", "INDA", "MCHI",
    ]
    rebalance = "M"
    lookback = 530

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        is_year_end = ctx.is_month_end and ctx.date.month == 12
        if not is_year_end and ctx.holdings:
            return None

        year_end = prices[self.universe].groupby(prices.index.year).last()
        if not is_year_end:
            year_end = year_end[year_end.index < ctx.date.year]
        if len(year_end) < 2:
            return None

        formation = year_end.iloc[-1] / year_end.iloc[-2] - 1.0
        if formation.isna().any():
            return None

        ranked = sorted(self.universe, key=lambda t: (-float(formation[t]), t))
        winners = set(ranked[:N_WINNERS])

        basket = 1.0 / len(self.universe)
        short = 1.0 / N_WINNERS
        return {t: (basket - short if t in winners else basket) for t in self.universe}
