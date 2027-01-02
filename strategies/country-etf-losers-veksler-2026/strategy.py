"""Avoid the winners: country ETFs against last year's leaders.

Paper: Veksler, V., Puppala, S. and Pinsky, E. (2026), "Avoid the Winners?
Momentum and Reversal Among Single-Market Equity ETFs", International Journal of
Financial Studies 14(12), 345. doi:10.3390/ijfs14120345

Rules (meta.json "rules"):
1. The universe is fixed: ARGT, EWA, EWC, EWG, EWJ, EWL, EWP, EWS, EWT, EWU,
   EWW, EWY, EWZ, INDA and MCHI.
2. The portfolio is formed once a year, at the close of the last NYSE session of
   December. Each ETF's formation return is its adjusted close on that date
   divided by its adjusted close on the last session of the previous December,
   minus 1.
3. Rank the fifteen ETFs by formation return from highest to lowest. The five
   highest are the Winners (ties broken alphabetically by ticker, our choice).
4. Long leg: +1/15 of NAV in each of the fifteen ETFs, which is the
   equal-weighted benchmark portfolio.
5. Short leg: -1/5 of NAV in each of the five Winners. The two legs are netted
   into one position: each Winner has weight -2/15 and each of the other ten
   ETFs +1/15, so the portfolio is 2/3 long, 2/3 short and zero net. The rest of
   the capital stays in cash.
6. Hold the positions unchanged until the next December formation, letting the
   weights drift with prices. There is no interim rebalancing, filter, stop or
   volatility scaling.

Implementation notes
* A calendar year's closing price is the last row of that year in the history.
* New weights are returned on the December month-end. On other decision dates
  the strategy returns None (no change) while it holds a position.
* With no position outside a December month-end (the engine's forced first
  decision), the ranking of the most recently completed calendar year is used, so
  the portfolio is invested when reporting starts.
* If any ETF lacks either year-end close, nothing is traded.
* lookback = 520 sessions reaches back to the year-end close two Decembers before
  any date in the current year.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_WINNERS = 5
FORMATION_MONTH = 12


class Strategy(BaseStrategy):
    universe = [
        "ARGT", "EWA", "EWC", "EWG", "EWJ", "EWL", "EWP", "EWS",
        "EWT", "EWU", "EWW", "EWY", "EWZ", "INDA", "MCHI",
    ]
    rebalance = "M"
    lookback = 520

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        is_formation = ctx.date.month == FORMATION_MONTH and ctx.is_month_end
        if not is_formation and ctx.holdings:
            return None

        # The latest calendar year whose December has closed.
        year = ctx.date.year if is_formation else ctx.date.year - 1

        year_end = prices.loc[~prices.index.year.duplicated(keep="last"), self.universe]
        year_end = year_end.set_axis(year_end.index.year, axis=0)
        if year not in year_end.index or year - 1 not in year_end.index:
            return None

        returns = year_end.loc[year] / year_end.loc[year - 1] - 1.0
        if not np.isfinite(returns.to_numpy(dtype=float)).all():
            return None

        ranked = sorted(self.universe, key=lambda t: (-float(returns[t]), t))
        winners = set(ranked[:N_WINNERS])

        long_weight = 1.0 / len(self.universe)
        short_weight = 1.0 / N_WINNERS
        return {t: long_weight - (short_weight if t in winners else 0.0) for t in self.universe}
